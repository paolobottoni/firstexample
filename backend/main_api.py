import uvicorn
import os, json
import time as time_module
import logging
from fastapi import Depends, FastAPI, HTTPException, Request, status, Body
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from pydantic_classes import *
from sql_alchemy import *

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

############################################
#
#   Initialize the database
#
############################################

def init_db():
    SQLALCHEMY_DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./data/Class_Diagram.db")
    # Ensure local SQLite directory exists (safe no-op for other DBs)
    os.makedirs("data", exist_ok=True)
    engine = create_engine(
        SQLALCHEMY_DATABASE_URL,
        connect_args={"check_same_thread": False},
        pool_size=10,
        max_overflow=20,
        pool_pre_ping=True,
        echo=False
    )
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)
    return SessionLocal

app = FastAPI(
    title="Class_Diagram API",
    description="Auto-generated REST API with full CRUD operations, relationship management, and advanced features",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_tags=[
        {"name": "System", "description": "System health and statistics"},
        {"name": "SecondClass", "description": "Operations for SecondClass entities"},
        {"name": "SecondClass Relationships", "description": "Manage SecondClass relationships"},
        {"name": "SecondClass Methods", "description": "Execute SecondClass methods"},
        {"name": "FirstClass", "description": "Operations for FirstClass entities"},
        {"name": "FirstClass Relationships", "description": "Manage FirstClass relationships"},
        {"name": "FirstClass Methods", "description": "Execute FirstClass methods"},
    ]
)

# Enable CORS for all origins (for development)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Or restrict to ["http://localhost:3000"]
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

############################################
#
#   Middleware
#
############################################

# Request logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all incoming requests and responses."""
    logger.info(f"Incoming request: {request.method} {request.url.path}")
    response = await call_next(request)
    logger.info(f"Response status: {response.status_code}")
    return response

# Request timing middleware
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    """Add processing time header to all responses."""
    start_time = time_module.time()
    response = await call_next(request)
    process_time = time_module.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response

############################################
#
#   Exception Handlers
#
############################################

# Global exception handlers
@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    """Handle ValueError exceptions."""
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            "error": "Bad Request",
            "message": str(exc),
            "detail": "Invalid input data provided"
        }
    )


@app.exception_handler(IntegrityError)
async def integrity_error_handler(request: Request, exc: IntegrityError):
    """Handle database integrity errors."""
    logger.error(f"Database integrity error: {exc}")

    # Extract more detailed error information
    error_detail = str(exc.orig) if hasattr(exc, 'orig') else str(exc)

    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={
            "error": "Conflict",
            "message": "Data conflict occurred",
            "detail": error_detail
        }
    )


@app.exception_handler(SQLAlchemyError)
async def sqlalchemy_error_handler(request: Request, exc: SQLAlchemyError):
    """Handle general SQLAlchemy errors."""
    logger.error(f"Database error: {exc}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Internal Server Error",
            "message": "Database operation failed",
            "detail": "An internal database error occurred"
        }
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions with consistent format."""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.detail if isinstance(exc.detail, str) else "HTTP Error",
            "message": exc.detail,
            "detail": f"HTTP {exc.status_code} error occurred"
        }
    )

# Initialize database session
SessionLocal = init_db()
# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    except Exception:
        db.rollback()
        logger.error("Database session rollback due to exception")
        raise
    finally:
        db.close()

############################################
#
#   Global API endpoints
#
############################################

@app.get("/", tags=["System"])
def root():
    """Root endpoint - API information"""
    return {
        "name": "Class_Diagram API",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health", tags=["System"])
def health_check():
    """Health check endpoint for monitoring"""
    from datetime import datetime
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "database": "connected"
    }


@app.get("/statistics", tags=["System"])
def get_statistics(database: Session = Depends(get_db)):
    """Get database statistics for all entities"""
    stats = {}
    stats["secondclass_count"] = database.query(SecondClass).count()
    stats["firstclass_count"] = database.query(FirstClass).count()
    stats["total_entities"] = sum(stats.values())
    return stats


############################################
#
#   BESSER Action Language standard lib
#
############################################


async def BAL_size(sequence:list) -> int:
    return len(sequence)

async def BAL_is_empty(sequence:list) -> bool:
    return len(sequence) == 0

async def BAL_add(sequence:list, elem) -> None:
    sequence.append(elem)

async def BAL_remove(sequence:list, elem) -> None:
    sequence.remove(elem)

async def BAL_contains(sequence:list, elem) -> bool:
    return elem in sequence

async def BAL_filter(sequence:list, predicate) -> list:
    return [elem for elem in sequence if predicate(elem)]

async def BAL_forall(sequence:list, predicate) -> bool:
    for elem in sequence:
        if not predicate(elem):
            return False
    return True

async def BAL_exists(sequence:list, predicate) -> bool:
    for elem in sequence:
        if predicate(elem):
            return True
    return False

async def BAL_one(sequence:list, predicate) -> bool:
    found = False
    for elem in sequence:
        if predicate(elem):
            if found:
                return False
            found = True
    return found

async def BAL_is_unique(sequence:list, mapping) -> bool:
    mapped = [mapping(elem) for elem in sequence]
    return len(set(mapped)) == len(mapped)

async def BAL_map(sequence:list, mapping) -> list:
    return [mapping(elem) for elem in sequence]

async def BAL_reduce(sequence:list, reduce_fn, aggregator) -> any:
    for elem in sequence:
        aggregator = reduce_fn(aggregator, elem)
    return aggregator


############################################
#
#   SecondClass functions
#
############################################

@app.get("/secondclass/", response_model=None, tags=["SecondClass"])
def get_all_secondclass(detailed: bool = False, database: Session = Depends(get_db)) -> list:
    from sqlalchemy.orm import joinedload

    # Use detailed=true to get entities with eagerly loaded relationships (for tables with lookup columns)
    if detailed:
        # Eagerly load all relationships to avoid N+1 queries
        query = database.query(SecondClass)
        query = query.options(joinedload(SecondClass.parent))
        secondclass_list = query.all()

        # Serialize with relationships included
        result = []
        for secondclass_item in secondclass_list:
            item_dict = secondclass_item.__dict__.copy()
            item_dict.pop('_sa_instance_state', None)

            # Add many-to-one relationships (foreign keys for lookup columns)
            if secondclass_item.parent:
                related_obj = secondclass_item.parent
                related_dict = related_obj.__dict__.copy()
                related_dict.pop('_sa_instance_state', None)
                item_dict['parent'] = related_dict
            else:
                item_dict['parent'] = None


            result.append(item_dict)
        return result
    else:
        # Default: return flat entities (faster for charts/widgets without lookup columns)
        return database.query(SecondClass).all()


@app.get("/secondclass/count/", response_model=None, tags=["SecondClass"])
def get_count_secondclass(database: Session = Depends(get_db)) -> dict:
    """Get the total count of SecondClass entities"""
    count = database.query(SecondClass).count()
    return {"count": count}


@app.get("/secondclass/paginated/", response_model=None, tags=["SecondClass"])
def get_paginated_secondclass(skip: int = 0, limit: int = 100, detailed: bool = False, database: Session = Depends(get_db)) -> dict:
    """Get paginated list of SecondClass entities"""
    total = database.query(SecondClass).count()
    secondclass_list = database.query(SecondClass).offset(skip).limit(limit).all()
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "data": secondclass_list
    }


@app.get("/secondclass/search/", response_model=None, tags=["SecondClass"])
def search_secondclass(
    database: Session = Depends(get_db)
) -> list:
    """Search SecondClass entities by attributes"""
    query = database.query(SecondClass)


    results = query.all()
    return results


@app.get("/secondclass/{secondclass_id}/", response_model=None, tags=["SecondClass"])
async def get_secondclass(secondclass_id: int, database: Session = Depends(get_db)) -> SecondClass:
    db_secondclass = database.query(SecondClass).filter(SecondClass.id == secondclass_id).first()
    if db_secondclass is None:
        raise HTTPException(status_code=404, detail="SecondClass not found")

    response_data = {
        "secondclass": db_secondclass,
}
    return response_data



@app.post("/secondclass/", response_model=None, tags=["SecondClass"])
async def create_secondclass(secondclass_data: SecondClassCreate, database: Session = Depends(get_db)) -> SecondClass:


    db_secondclass = SecondClass(
        id=secondclass_data.id        )

    database.add(db_secondclass)
    database.commit()
    database.refresh(db_secondclass)




    return db_secondclass


@app.post("/secondclass/bulk/", response_model=None, tags=["SecondClass"])
async def bulk_create_secondclass(items: list[SecondClassCreate], database: Session = Depends(get_db)) -> dict:
    """Create multiple SecondClass entities at once"""
    created_items = []
    errors = []

    for idx, item_data in enumerate(items):
        try:
            # Basic validation for each item

            db_secondclass = SecondClass(
                id=item_data.id            )
            database.add(db_secondclass)
            database.flush()  # Get ID without committing
            created_items.append(db_secondclass.id)
        except Exception as e:
            errors.append({"index": idx, "error": str(e)})

    if errors:
        database.rollback()
        raise HTTPException(status_code=400, detail={"message": "Bulk creation failed", "errors": errors})

    database.commit()
    return {
        "created_count": len(created_items),
        "created_ids": created_items,
        "message": f"Successfully created {len(created_items)} SecondClass entities"
    }


@app.delete("/secondclass/bulk/", response_model=None, tags=["SecondClass"])
async def bulk_delete_secondclass(ids: list[int], database: Session = Depends(get_db)) -> dict:
    """Delete multiple SecondClass entities at once"""
    deleted_count = 0
    not_found = []

    for item_id in ids:
        db_secondclass = database.query(SecondClass).filter(SecondClass.id == item_id).first()
        if db_secondclass:
            database.delete(db_secondclass)
            deleted_count += 1
        else:
            not_found.append(item_id)

    database.commit()

    return {
        "deleted_count": deleted_count,
        "not_found": not_found,
        "message": f"Successfully deleted {deleted_count} SecondClass entities"
    }

@app.put("/secondclass/{secondclass_id}/", response_model=None, tags=["SecondClass"])
async def update_secondclass(secondclass_id: int, secondclass_data: SecondClassCreate, database: Session = Depends(get_db)) -> SecondClass:
    db_secondclass = database.query(SecondClass).filter(SecondClass.id == secondclass_id).first()
    if db_secondclass is None:
        raise HTTPException(status_code=404, detail="SecondClass not found")

    setattr(db_secondclass, 'id', secondclass_data.id)
    database.commit()
    database.refresh(db_secondclass)

    return db_secondclass


@app.delete("/secondclass/{secondclass_id}/", response_model=None, tags=["SecondClass"])
async def delete_secondclass(secondclass_id: int, database: Session = Depends(get_db)):
    db_secondclass = database.query(SecondClass).filter(SecondClass.id == secondclass_id).first()
    if db_secondclass is None:
        raise HTTPException(status_code=404, detail="SecondClass not found")
    database.delete(db_secondclass)
    database.commit()
    return db_secondclass



############################################
#   SecondClass Method Endpoints
############################################




@app.post("/secondclass/{secondclass_id}/methods/setId/", response_model=None, tags=["SecondClass Methods"])
async def execute_secondclass_setId(
    secondclass_id: int,
    params: dict = Body(default=None, embed=True),
    database: Session = Depends(get_db)
):
    """
    Execute the setId method on a SecondClass instance.

    Parameters:
    - newId: Any    """
    # Retrieve the entity from the database
    _secondclass_object = database.query(SecondClass).filter(SecondClass.id == secondclass_id).first()
    if _secondclass_object is None:
        raise HTTPException(status_code=404, detail="SecondClass not found")

    # Prepare method parameters
    newId = params.get('newId')

    # Execute the method
    try:
        # Capture stdout to include print outputs in the response
        import io
        import sys
        captured_output = io.StringIO()
        sys.stdout = captured_output

        async def wrapper(_secondclass_object):
            """Add your docstring here."""
            # Add your implementation here
            _secondclass_object.id = newId


        result = await wrapper(_secondclass_object)
        # Commit DB
        database.commit()
        database.refresh(_secondclass_object)

        # Restore stdout
        sys.stdout = sys.__stdout__
        output = captured_output.getvalue()

        return {
            "secondclass_id": secondclass_id,
            "method": "setId",
            "status": "executed",
            "result": str(result) if result is not None else None,
            "output": output if output else None
        }
    except Exception as e:
        sys.stdout = sys.__stdout__
        raise HTTPException(status_code=500, detail=f"Method execution failed: {str(e)}")



############################################
#
#   FirstClass functions
#
############################################

@app.get("/firstclass/", response_model=None, tags=["FirstClass"])
def get_all_firstclass(detailed: bool = False, database: Session = Depends(get_db)) -> list:
    from sqlalchemy.orm import joinedload

    # Use detailed=true to get entities with eagerly loaded relationships (for tables with lookup columns)
    if detailed:
        # Eagerly load all relationships to avoid N+1 queries
        query = database.query(FirstClass)
        query = query.options(joinedload(FirstClass.secondclass))
        firstclass_list = query.all()

        # Serialize with relationships included
        result = []
        for firstclass_item in firstclass_list:
            item_dict = firstclass_item.__dict__.copy()
            item_dict.pop('_sa_instance_state', None)

            # Add many-to-one relationships (foreign keys for lookup columns)
            if firstclass_item.secondclass:
                related_obj = firstclass_item.secondclass
                related_dict = related_obj.__dict__.copy()
                related_dict.pop('_sa_instance_state', None)
                item_dict['secondclass'] = related_dict
            else:
                item_dict['secondclass'] = None


            result.append(item_dict)
        return result
    else:
        # Default: return flat entities (faster for charts/widgets without lookup columns)
        return database.query(FirstClass).all()


@app.get("/firstclass/count/", response_model=None, tags=["FirstClass"])
def get_count_firstclass(database: Session = Depends(get_db)) -> dict:
    """Get the total count of FirstClass entities"""
    count = database.query(FirstClass).count()
    return {"count": count}


@app.get("/firstclass/paginated/", response_model=None, tags=["FirstClass"])
def get_paginated_firstclass(skip: int = 0, limit: int = 100, detailed: bool = False, database: Session = Depends(get_db)) -> dict:
    """Get paginated list of FirstClass entities"""
    total = database.query(FirstClass).count()
    firstclass_list = database.query(FirstClass).offset(skip).limit(limit).all()
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "data": firstclass_list
    }


@app.get("/firstclass/search/", response_model=None, tags=["FirstClass"])
def search_firstclass(
    database: Session = Depends(get_db)
) -> list:
    """Search FirstClass entities by attributes"""
    query = database.query(FirstClass)


    results = query.all()
    return results


@app.get("/firstclass/{firstclass_id}/", response_model=None, tags=["FirstClass"])
async def get_firstclass(firstclass_id: int, database: Session = Depends(get_db)) -> FirstClass:
    db_firstclass = database.query(FirstClass).filter(FirstClass.id == firstclass_id).first()
    if db_firstclass is None:
        raise HTTPException(status_code=404, detail="FirstClass not found")

    response_data = {
        "firstclass": db_firstclass,
}
    return response_data



@app.post("/firstclass/", response_model=None, tags=["FirstClass"])
async def create_firstclass(firstclass_data: FirstClassCreate, database: Session = Depends(get_db)) -> FirstClass:

    if firstclass_data.secondclass is not None:
        db_secondclass = database.query(SecondClass).filter(SecondClass.id == firstclass_data.secondclass).first()
        if not db_secondclass:
            raise HTTPException(status_code=400, detail="SecondClass not found")
    else:
        raise HTTPException(status_code=400, detail="SecondClass ID is required")

    db_firstclass = FirstClass(
        id=firstclass_data.id,        secondclass_id=firstclass_data.secondclass        )

    database.add(db_firstclass)
    database.commit()
    database.refresh(db_firstclass)




    return db_firstclass


@app.post("/firstclass/bulk/", response_model=None, tags=["FirstClass"])
async def bulk_create_firstclass(items: list[FirstClassCreate], database: Session = Depends(get_db)) -> dict:
    """Create multiple FirstClass entities at once"""
    created_items = []
    errors = []

    for idx, item_data in enumerate(items):
        try:
            # Basic validation for each item
            if not item_data.secondclass:
                raise ValueError("SecondClass ID is required")

            db_firstclass = FirstClass(
                id=item_data.id,                secondclass_id=item_data.secondclass            )
            database.add(db_firstclass)
            database.flush()  # Get ID without committing
            created_items.append(db_firstclass.id)
        except Exception as e:
            errors.append({"index": idx, "error": str(e)})

    if errors:
        database.rollback()
        raise HTTPException(status_code=400, detail={"message": "Bulk creation failed", "errors": errors})

    database.commit()
    return {
        "created_count": len(created_items),
        "created_ids": created_items,
        "message": f"Successfully created {len(created_items)} FirstClass entities"
    }


@app.delete("/firstclass/bulk/", response_model=None, tags=["FirstClass"])
async def bulk_delete_firstclass(ids: list[int], database: Session = Depends(get_db)) -> dict:
    """Delete multiple FirstClass entities at once"""
    deleted_count = 0
    not_found = []

    for item_id in ids:
        db_firstclass = database.query(FirstClass).filter(FirstClass.id == item_id).first()
        if db_firstclass:
            database.delete(db_firstclass)
            deleted_count += 1
        else:
            not_found.append(item_id)

    database.commit()

    return {
        "deleted_count": deleted_count,
        "not_found": not_found,
        "message": f"Successfully deleted {deleted_count} FirstClass entities"
    }

@app.put("/firstclass/{firstclass_id}/", response_model=None, tags=["FirstClass"])
async def update_firstclass(firstclass_id: int, firstclass_data: FirstClassCreate, database: Session = Depends(get_db)) -> FirstClass:
    db_firstclass = database.query(FirstClass).filter(FirstClass.id == firstclass_id).first()
    if db_firstclass is None:
        raise HTTPException(status_code=404, detail="FirstClass not found")

    setattr(db_firstclass, 'id', firstclass_data.id)
    if firstclass_data.secondclass is not None:
        db_secondclass = database.query(SecondClass).filter(SecondClass.id == firstclass_data.secondclass).first()
        if not db_secondclass:
            raise HTTPException(status_code=400, detail="SecondClass not found")
        setattr(db_firstclass, 'secondclass_id', firstclass_data.secondclass)
    database.commit()
    database.refresh(db_firstclass)

    return db_firstclass


@app.delete("/firstclass/{firstclass_id}/", response_model=None, tags=["FirstClass"])
async def delete_firstclass(firstclass_id: int, database: Session = Depends(get_db)):
    db_firstclass = database.query(FirstClass).filter(FirstClass.id == firstclass_id).first()
    if db_firstclass is None:
        raise HTTPException(status_code=404, detail="FirstClass not found")
    database.delete(db_firstclass)
    database.commit()
    return db_firstclass



############################################
#   FirstClass Method Endpoints
############################################




@app.post("/firstclass/{firstclass_id}/methods/getId/", response_model=None, tags=["FirstClass Methods"])
async def execute_firstclass_getId(
    firstclass_id: int,
    params: dict = Body(default=None, embed=True),
    database: Session = Depends(get_db)
):
    """
    Execute the getId method on a FirstClass instance.
    """
    # Retrieve the entity from the database
    _firstclass_object = database.query(FirstClass).filter(FirstClass.id == firstclass_id).first()
    if _firstclass_object is None:
        raise HTTPException(status_code=404, detail="FirstClass not found")

    # Prepare method parameters

    # Execute the method
    try:
        # Capture stdout to include print outputs in the response
        import io
        import sys
        captured_output = io.StringIO()
        sys.stdout = captured_output

        async def wrapper(_firstclass_object):
            """Add your docstring here."""
            # Add your implementation here
            return id


        result = await wrapper(_firstclass_object)
        # Commit DB
        database.commit()
        database.refresh(_firstclass_object)

        # Restore stdout
        sys.stdout = sys.__stdout__
        output = captured_output.getvalue()

        return {
            "firstclass_id": firstclass_id,
            "method": "getId",
            "status": "executed",
            "result": str(result) if result is not None else None,
            "output": output if output else None
        }
    except Exception as e:
        sys.stdout = sys.__stdout__
        raise HTTPException(status_code=500, detail=f"Method execution failed: {str(e)}")





############################################
# Maintaining the server
############################################
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)



