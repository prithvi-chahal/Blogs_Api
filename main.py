from fastapi import FastAPI , Depends, HTTPException , Query
from sqlalchemy.orm import Session
from database import engine , SessionLocal
import models , schemas
from auth import create_token , verify_token

models.Base.metadata.create_all(bind = engine)

app = FastAPI()

#DB dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Login api
@app.post("/login")
def login():

    return {
        "access_token": create_token({"user" : "admin",}),
        "token_type": "bearer"
    }

            
# home api
@app.get("/")
def home():
    return{
        "Msg" : "This is Blog API"
    }


# Create blog api (Protected)
@app.post("/blogs", response_model= schemas.BlogResponse)
def create_blog(blog:schemas.BlogCreate, db:Session = Depends(get_db) , user = Depends(verify_token)):

    new_blog = models.Blog(
        title = blog.title,
        content = blog.content
    )

    db.add(new_blog)
    db.commit()
    db.refresh(new_blog)

    return new_blog


# Get all blogs api
@app.get("/blogs")
def get_all_blogs(page:int = 1,
                  limit:int = 5,
                  search:str = Query(default = ""),
                  db:Session = Depends(get_db)):

    query = db.query(models.Blog)

    if search:
        query = query.filter(models.Blog.title.ilike(f"%{search}%"))

    total = query.count()
    start = (page - 1) * limit
    blogs = query.offset(start).limit(limit).all()    

    
    if not blogs:
        raise HTTPException(
            status_code= 404,
            detail= "Blogs not found"
        )


    return {
        "Page" : page,
        "Limit" : limit,
        "Total" : total,
        "Data" : blogs
    }


# Get single blog api
@app.get("/blogs/{id}", response_model= schemas.BlogResponse)
def get_single_blog(id:int, db:Session = Depends(get_db)):
    user_id = db.query(models.Blog).filter(id == models.Blog.id).first()

    if user_id is None:
        raise HTTPException(
            status_code= 404,
            detail= f"Blog id {id} not found"
        )

    return user_id


# Update blog api (Protected) 
@app.put("/blogs/{id}",response_model= schemas.BlogResponse)
def update_blog(id:int, blog:schemas.BlogCreate , db:Session = Depends(get_db),user = Depends(verify_token)):
    existing_id = db.query(models.Blog).filter(id == models.Blog.id).first()

    if existing_id is None:
        raise HTTPException(
            status_code= 404,
            detail= f"Blog id {id} not found "
        )

    existing_id.title = blog.title
    existing_id.content = blog.content

    db.commit()
    db.refresh(existing_id)

    return existing_id

# Delete blog api (Protected)
@app.delete("/blogs/{id}")
def delete_update(id:int,db:Session = Depends(get_db), user = Depends(verify_token)):
    blog_id = db.query(models.Blog).filter(id == models.Blog.id).first()

    if blog_id is None:
        raise HTTPException(
            status_code= 404,
            detail= f"Blog id {id} not found"
        ) 

    db.delete(blog_id)
    db.commit()

    return f"Blog id {id} deleted successfully"
    


