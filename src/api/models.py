"""Pydantic models for API requests and responses"""
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


# Request Models
class DataLoadRequest(BaseModel):
    """Request to load data from sources"""
    sources: Dict[str, str] = Field(
        ...,
        description="Dictionary mapping table names to CSV file paths"
    )
    source_type: str = Field(
        default="csv",
        description="Type of data source (csv, dataframe)"
    )


class QueryRequest(BaseModel):
    """Request to query data using natural language"""
    query: str = Field(..., description="Natural language query")
    execute: bool = Field(default=True, description="Whether to execute the query")


class InsightRequest(BaseModel):
    """Request to generate insights"""
    table_name: Optional[str] = Field(None, description="Table to analyze")
    questions: Optional[List[str]] = Field(None, description="Specific questions to answer")
    num_questions: int = Field(default=5, description="Number of questions to auto-generate")


class ChartConfig(BaseModel):
    """Configuration for a single chart"""
    type: str = Field(..., description="Chart type (bar, line, scatter, etc.)")
    x_col: Optional[str] = Field(None, description="X-axis column")
    y_col: Optional[str] = Field(None, description="Y-axis column")
    title: str = Field(..., description="Chart title")
    color_col: Optional[str] = Field(None, description="Column for color coding")
    interactive: bool = Field(default=False, description="Create interactive chart")
    filename: Optional[str] = Field(None, description="Output filename")


class VisualizationRequest(BaseModel):
    """Request to create visualizations"""
    table_name: str = Field(..., description="Table to visualize")
    charts: List[ChartConfig] = Field(..., description="List of chart configurations")


class FullAnalysisRequest(BaseModel):
    """Request for complete analysis workflow"""
    query: Optional[str] = Field(None, description="Optional SQL query in natural language")
    table_name: Optional[str] = Field(None, description="Table to analyze if no query")
    generate_insights: bool = Field(default=True, description="Generate insights")
    create_visualizations: bool = Field(default=True, description="Create visualizations")
    num_insights: int = Field(default=5, description="Number of insights to generate")


# Response Models
class BaseResponse(BaseModel):
    """Base response model"""
    success: bool = Field(..., description="Whether the operation was successful")
    message: Optional[str] = Field(None, description="Optional message")
    error: Optional[str] = Field(None, description="Error message if failed")


class DataLoadResponse(BaseResponse):
    """Response for data loading"""
    tables: Optional[Dict[str, Any]] = Field(None, description="Information about loaded tables")
    total_tables: Optional[int] = Field(None, description="Total number of tables")


class QueryResponse(BaseResponse):
    """Response for query execution"""
    query: Optional[str] = Field(None, description="Original natural language query")
    sql: Optional[str] = Field(None, description="Generated SQL query")
    result: Optional[List[Dict[str, Any]]] = Field(None, description="Query results")
    rows: Optional[int] = Field(None, description="Number of rows in result")
    columns: Optional[List[str]] = Field(None, description="Column names in result")


class InsightResponse(BaseResponse):
    """Response for insight generation"""
    table_name: Optional[str] = Field(None, description="Table analyzed")
    questions: Optional[List[str]] = Field(None, description="Questions answered")
    insights: Optional[Dict[str, str]] = Field(None, description="Generated insights")
    num_insights: Optional[int] = Field(None, description="Number of insights generated")


class ChartResult(BaseModel):
    """Result for a single chart"""
    success: bool
    chart_type: str
    filepath: Optional[str] = None
    filename: Optional[str] = None
    error: Optional[str] = None


class VisualizationResponse(BaseResponse):
    """Response for visualization creation"""
    total_charts: Optional[int] = Field(None, description="Total charts requested")
    successful_charts: Optional[int] = Field(None, description="Charts created successfully")
    charts: Optional[List[ChartResult]] = Field(None, description="Individual chart results")


class FullAnalysisResponse(BaseResponse):
    """Response for full analysis"""
    timestamp: Optional[str] = Field(None, description="Analysis timestamp")
    steps: Optional[Dict[str, Any]] = Field(None, description="Results for each analysis step")


class SystemSummaryResponse(BaseModel):
    """Response for system summary"""
    loaded_tables: List[str] = Field(..., description="List of loaded table names")
    table_info: Dict[str, Any] = Field(..., description="Detailed information about tables")
    agents: Dict[str, str] = Field(..., description="Agent status information")
    output_directory: str = Field(..., description="Output directory path")


class HealthResponse(BaseModel):
    """Health check response"""
    status: str = Field(..., description="Service status")
    version: str = Field(..., description="API version")
    environment: str = Field(..., description="Environment (development/production)")
    agents_initialized: bool = Field(..., description="Whether agents are initialized")
