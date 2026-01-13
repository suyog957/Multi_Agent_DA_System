"""FastAPI application for Multi-Agent Data Analysis System"""
from fastapi import FastAPI, HTTPException, UploadFile, File, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from typing import List
import pandas as pd
from pathlib import Path
import tempfile
import os

from .models import (
    DataLoadRequest, DataLoadResponse,
    QueryRequest, QueryResponse,
    InsightRequest, InsightResponse,
    VisualizationRequest, VisualizationResponse,
    FullAnalysisRequest, FullAnalysisResponse,
    SystemSummaryResponse, HealthResponse
)
from ..orchestrator import MultiAgentOrchestrator
from ..core.config import settings
from ..core.logging import logger


# Initialize FastAPI app
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Multi-Agent Data Analysis System with SQL, Insight, and Visualization agents",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global orchestrator instance
orchestrator: MultiAgentOrchestrator = None


@app.on_event("startup")
async def startup_event():
    """Initialize the orchestrator on startup"""
    global orchestrator
    orchestrator = MultiAgentOrchestrator()
    logger.info("api_started", version=settings.app_version)


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("api_shutdown")


@app.get("/", response_model=dict)
async def root():
    """Root endpoint with API information"""
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "status": "running",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy",
        version=settings.app_version,
        environment=settings.environment,
        agents_initialized=orchestrator is not None
    )


@app.get("/summary", response_model=SystemSummaryResponse)
async def get_summary():
    """Get system summary and loaded data information"""
    if not orchestrator:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Orchestrator not initialized"
        )

    summary = orchestrator.get_summary()
    return SystemSummaryResponse(**summary)


@app.post("/data/load", response_model=DataLoadResponse)
async def load_data(request: DataLoadRequest):
    """
    Load data from CSV files

    Example:
    ```json
    {
        "sources": {
            "sales": "/path/to/sales.csv",
            "customers": "/path/to/customers.csv"
        },
        "source_type": "csv"
    }
    ```
    """
    if not orchestrator:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Orchestrator not initialized"
        )

    try:
        result = orchestrator.load_data(request.sources, request.source_type)
        return DataLoadResponse(
            success=result["success"],
            tables=result.get("tables"),
            total_tables=result.get("total_tables"),
            message="Data loaded successfully" if result["success"] else "Some tables failed to load"
        )
    except Exception as e:
        logger.error("data_load_api_error", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@app.post("/data/upload", response_model=DataLoadResponse)
async def upload_data(files: List[UploadFile] = File(...)):
    """
    Upload CSV files directly

    Accepts multiple CSV files and loads them into the system.
    The table name will be derived from the filename (without extension).
    """
    if not orchestrator:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Orchestrator not initialized"
        )

    try:
        sources = {}

        # Save uploaded files temporarily
        temp_dir = Path(tempfile.mkdtemp())

        for file in files:
            if not file.filename.endswith('.csv'):
                continue

            # Save file
            file_path = temp_dir / file.filename
            content = await file.read()
            with open(file_path, 'wb') as f:
                f.write(content)

            # Use filename (without extension) as table name
            table_name = file.filename.replace('.csv', '')
            sources[table_name] = str(file_path)

        if not sources:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No valid CSV files uploaded"
            )

        # Load data
        result = orchestrator.load_data(sources, "csv")

        return DataLoadResponse(
            success=result["success"],
            tables=result.get("tables"),
            total_tables=result.get("total_tables"),
            message="Files uploaded and loaded successfully" if result["success"] else "Some files failed to load"
        )

    except Exception as e:
        logger.error("data_upload_api_error", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@app.post("/query", response_model=QueryResponse)
async def query_data(request: QueryRequest):
    """
    Query data using natural language

    Example:
    ```json
    {
        "query": "What are the top 10 products by sales?",
        "execute": true
    }
    ```
    """
    if not orchestrator:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Orchestrator not initialized"
        )

    try:
        result = orchestrator.query_data(request.query, request.execute)

        if not result.get("success"):
            return QueryResponse(
                success=False,
                error=result.get("error", "Query failed"),
                query=request.query
            )

        # Convert DataFrame to list of dicts if present
        query_result = None
        if "result" in result and result["result"] is not None:
            df = result["result"]
            if isinstance(df, pd.DataFrame):
                query_result = df.to_dict(orient='records')

        return QueryResponse(
            success=True,
            query=result.get("query"),
            sql=result.get("sql"),
            result=query_result,
            rows=result.get("rows"),
            columns=result.get("columns"),
            message="Query executed successfully"
        )

    except Exception as e:
        logger.error("query_api_error", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@app.post("/insights", response_model=InsightResponse)
async def generate_insights(request: InsightRequest):
    """
    Generate business insights from data

    Example:
    ```json
    {
        "table_name": "sales",
        "num_questions": 5
    }
    ```
    """
    if not orchestrator:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Orchestrator not initialized"
        )

    try:
        result = orchestrator.generate_insights(
            table_name=request.table_name,
            questions=request.questions,
            num_questions=request.num_questions
        )

        if not result.get("success"):
            return InsightResponse(
                success=False,
                error=result.get("error", "Insight generation failed")
            )

        return InsightResponse(
            success=True,
            table_name=result.get("table_name"),
            questions=result.get("questions"),
            insights=result.get("insights"),
            num_insights=result.get("num_insights", len(result.get("insights", {}))),
            message="Insights generated successfully"
        )

    except Exception as e:
        logger.error("insights_api_error", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@app.post("/visualizations", response_model=VisualizationResponse)
async def create_visualizations(request: VisualizationRequest):
    """
    Create data visualizations

    Example:
    ```json
    {
        "table_name": "sales",
        "charts": [
            {
                "type": "bar",
                "x_col": "product",
                "y_col": "revenue",
                "title": "Revenue by Product"
            }
        ]
    }
    ```
    """
    if not orchestrator:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Orchestrator not initialized"
        )

    if request.table_name not in orchestrator.dataframes:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Table '{request.table_name}' not found"
        )

    try:
        dataframe = orchestrator.dataframes[request.table_name]

        # Convert chart configs to dicts
        chart_configs = [chart.dict() for chart in request.charts]

        result = orchestrator.create_visualizations(dataframe, chart_configs)

        return VisualizationResponse(
            success=result["success"],
            total_charts=result.get("total_charts"),
            successful_charts=result.get("successful_charts"),
            charts=result.get("charts"),
            message=f"Created {result.get('successful_charts', 0)} visualizations"
        )

    except Exception as e:
        logger.error("visualizations_api_error", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@app.post("/analyze", response_model=FullAnalysisResponse)
async def run_full_analysis(request: FullAnalysisRequest):
    """
    Run complete analysis workflow

    Combines querying, insight generation, and visualization in one call.

    Example:
    ```json
    {
        "query": "Show monthly sales trends",
        "generate_insights": true,
        "create_visualizations": true,
        "num_insights": 5
    }
    ```
    """
    if not orchestrator:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Orchestrator not initialized"
        )

    try:
        result = orchestrator.run_full_analysis(
            query=request.query,
            table_name=request.table_name,
            generate_insights=request.generate_insights,
            create_visualizations=request.create_visualizations,
            num_insights=request.num_insights
        )

        # Convert any DataFrames in results to dicts
        if "steps" in result and "query" in result["steps"]:
            query_step = result["steps"]["query"]
            if "result" in query_step and isinstance(query_step["result"], pd.DataFrame):
                query_step["result"] = query_step["result"].to_dict(orient='records')

        return FullAnalysisResponse(
            success=result["success"],
            timestamp=result.get("timestamp"),
            steps=result.get("steps"),
            error=result.get("error"),
            message="Analysis completed" if result["success"] else "Analysis failed"
        )

    except Exception as e:
        logger.error("full_analysis_api_error", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@app.get("/visualizations/{filename}")
async def get_visualization(filename: str):
    """
    Download a specific visualization file

    Args:
        filename: Name of the visualization file
    """
    if not orchestrator:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Orchestrator not initialized"
        )

    viz_path = orchestrator.output_dir / "visualizations" / filename

    if not viz_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Visualization '{filename}' not found"
        )

    return FileResponse(
        path=str(viz_path),
        filename=filename,
        media_type='image/png' if filename.endswith('.png') else 'text/html'
    )


@app.delete("/data/{table_name}")
async def delete_table(table_name: str):
    """Delete a loaded table"""
    if not orchestrator:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Orchestrator not initialized"
        )

    if table_name not in orchestrator.dataframes:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Table '{table_name}' not found"
        )

    del orchestrator.dataframes[table_name]
    del orchestrator.table_schemas[table_name]

    logger.info("table_deleted", table=table_name)

    return {"success": True, "message": f"Table '{table_name}' deleted successfully"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "src.api.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.api_reload
    )
