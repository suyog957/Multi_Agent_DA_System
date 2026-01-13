"""Multi-Agent Orchestrator for coordinating data analysis workflow"""
from typing import Dict, List, Any, Optional
from pathlib import Path
import pandas as pd
from datetime import datetime

from ..agents import SQLAgent, InsightAgent, VisualizationAgent
from ..core.config import settings
from ..core.logging import logger


class MultiAgentOrchestrator:
    """
    Orchestrates multiple AI agents to perform end-to-end data analysis

    Workflow:
    1. Data Loading: Load datasets from various sources
    2. SQL Agent: Generate and execute queries from natural language
    3. Insight Agent: Analyze data and generate business insights
    4. Visualization Agent: Create visualizations for insights
    """

    def __init__(
        self,
        output_dir: str = "outputs",
        model_id: Optional[str] = None
    ):
        """
        Initialize the orchestrator with all agents

        Args:
            output_dir: Directory for outputs
            model_id: LLM model to use (defaults to settings)
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Initialize agents
        self.sql_agent = SQLAgent(model_id=model_id)
        self.insight_agent = InsightAgent(model_id=model_id)
        self.visualization_agent = VisualizationAgent(
            output_dir=str(self.output_dir / "visualizations")
        )

        # Storage for loaded data
        self.dataframes: Dict[str, pd.DataFrame] = {}
        self.table_schemas: Dict[str, List[str]] = {}

        logger.info("orchestrator_initialized", output_dir=str(self.output_dir))

    def load_data(
        self,
        data_sources: Dict[str, Any],
        source_type: str = "csv"
    ) -> Dict[str, Any]:
        """
        Load data from various sources

        Args:
            data_sources: Dictionary mapping table names to data sources
                         (file paths, DataFrames, etc.)
            source_type: Type of data source (csv, dataframe, etc.)

        Returns:
            Dictionary with loading results
        """
        logger.info("loading_data", num_sources=len(data_sources), type=source_type)

        results = {}

        for table_name, source in data_sources.items():
            try:
                if source_type == "csv":
                    df = pd.read_csv(source)
                elif source_type == "dataframe":
                    df = source
                else:
                    raise ValueError(f"Unsupported source type: {source_type}")

                self.dataframes[table_name] = df
                self.table_schemas[table_name] = list(df.columns)

                results[table_name] = {
                    "success": True,
                    "rows": len(df),
                    "columns": len(df.columns),
                    "schema": list(df.columns)
                }

                logger.info(
                    "data_loaded",
                    table=table_name,
                    rows=len(df),
                    columns=len(df.columns)
                )

            except Exception as e:
                logger.error("data_loading_failed", table=table_name, error=str(e))
                results[table_name] = {
                    "success": False,
                    "error": str(e)
                }

        return {
            "success": all(r.get("success", False) for r in results.values()),
            "tables": results,
            "total_tables": len(results)
        }

    def query_data(
        self,
        natural_language_query: str,
        execute: bool = True
    ) -> Dict[str, Any]:
        """
        Query data using natural language

        Args:
            natural_language_query: User's question in natural language
            execute: Whether to execute the query immediately

        Returns:
            Dictionary with query results
        """
        logger.info("querying_data", query=natural_language_query)

        if not self.dataframes:
            return {
                "success": False,
                "error": "No data loaded. Please load data first."
            }

        try:
            if execute:
                result = self.sql_agent.run(
                    natural_language_query,
                    self.table_schemas,
                    self.dataframes
                )
            else:
                # Just generate SQL without executing
                sql = self.sql_agent.generate_sql_query(
                    natural_language_query,
                    self.table_schemas
                )
                result = {
                    "success": True,
                    "query": natural_language_query,
                    "sql": sql,
                    "executed": False
                }

            logger.info("query_completed", success=result.get("success", False))
            return result

        except Exception as e:
            logger.error("query_failed", error=str(e))
            return {
                "success": False,
                "query": natural_language_query,
                "error": str(e)
            }

    def generate_insights(
        self,
        dataframe: pd.DataFrame = None,
        table_name: str = None,
        questions: Optional[List[str]] = None,
        num_questions: int = 5
    ) -> Dict[str, Any]:
        """
        Generate business insights from data

        Args:
            dataframe: DataFrame to analyze (if None, uses table_name)
            table_name: Name of table to analyze (if dataframe is None)
            questions: Specific questions to answer (if None, auto-generates)
            num_questions: Number of questions to generate if not provided

        Returns:
            Dictionary with insights
        """
        logger.info("generating_insights", table=table_name)

        # Get dataframe
        if dataframe is None:
            if table_name and table_name in self.dataframes:
                dataframe = self.dataframes[table_name]
            else:
                return {
                    "success": False,
                    "error": "No dataframe provided and table not found"
                }

        table_name = table_name or "data"

        try:
            if questions:
                # Answer specific questions
                insights = {}
                for question in questions:
                    result = self.insight_agent.run(question, dataframe)
                    if result.get("success"):
                        insights[question] = result["insight"]

                return {
                    "success": True,
                    "table_name": table_name,
                    "insights": insights,
                    "num_insights": len(insights)
                }
            else:
                # Auto-generate and answer questions
                result = self.insight_agent.analyze_dataset(
                    dataframe,
                    table_name,
                    num_questions
                )
                return result

        except Exception as e:
            logger.error("insight_generation_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }

    def create_visualizations(
        self,
        dataframe: pd.DataFrame,
        chart_configs: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Create multiple visualizations

        Args:
            dataframe: Data to visualize
            chart_configs: List of chart configurations

        Returns:
            Dictionary with visualization results
        """
        logger.info("creating_visualizations", num_charts=len(chart_configs))

        results = []

        for config in chart_configs:
            chart_type = config.pop("type", "bar")
            result = self.visualization_agent.run(chart_type, dataframe, config)
            results.append(result)

        successful = [r for r in results if r.get("success", False)]

        return {
            "success": len(successful) > 0,
            "total_charts": len(results),
            "successful_charts": len(successful),
            "charts": results
        }

    def run_full_analysis(
        self,
        query: Optional[str] = None,
        table_name: Optional[str] = None,
        generate_insights: bool = True,
        create_visualizations: bool = True,
        num_insights: int = 5
    ) -> Dict[str, Any]:
        """
        Run complete analysis workflow

        Args:
            query: Optional SQL query in natural language
            table_name: Table to analyze (if no query provided)
            generate_insights: Whether to generate insights
            create_visualizations: Whether to create visualizations
            num_insights: Number of insights to generate

        Returns:
            Complete analysis results
        """
        logger.info(
            "running_full_analysis",
            has_query=bool(query),
            table=table_name,
            insights=generate_insights,
            visualizations=create_visualizations
        )

        analysis_results = {
            "timestamp": datetime.now().isoformat(),
            "success": True,
            "steps": {}
        }

        try:
            # Step 1: Query data (if query provided)
            if query:
                query_result = self.query_data(query)
                analysis_results["steps"]["query"] = query_result

                if not query_result.get("success"):
                    analysis_results["success"] = False
                    return analysis_results

                # Use query result for further analysis
                dataframe = query_result.get("result")
                analysis_name = "query_result"
            else:
                # Use existing table
                if not table_name or table_name not in self.dataframes:
                    analysis_results["success"] = False
                    analysis_results["error"] = "No query or valid table name provided"
                    return analysis_results

                dataframe = self.dataframes[table_name]
                analysis_name = table_name

            # Step 2: Generate insights
            if generate_insights:
                insights_result = self.generate_insights(
                    dataframe=dataframe,
                    table_name=analysis_name,
                    num_questions=num_insights
                )
                analysis_results["steps"]["insights"] = insights_result

            # Step 3: Create visualizations
            if create_visualizations:
                # Auto-detect numeric and categorical columns
                numeric_cols = dataframe.select_dtypes(include=['number']).columns.tolist()
                categorical_cols = dataframe.select_dtypes(include=['object']).columns.tolist()

                chart_configs = []

                # Create appropriate visualizations based on data
                if len(numeric_cols) >= 2:
                    # Correlation heatmap
                    chart_configs.append({
                        "type": "heatmap",
                        "title": f"Correlation Heatmap - {analysis_name}"
                    })

                if len(numeric_cols) >= 1 and len(categorical_cols) >= 1:
                    # Bar chart: first categorical vs first numeric
                    chart_configs.append({
                        "type": "bar",
                        "x_col": categorical_cols[0],
                        "y_col": numeric_cols[0],
                        "title": f"{numeric_cols[0]} by {categorical_cols[0]}"
                    })

                if len(numeric_cols) >= 1:
                    # Histogram
                    chart_configs.append({
                        "type": "histogram",
                        "column": numeric_cols[0],
                        "title": f"Distribution of {numeric_cols[0]}"
                    })

                if chart_configs:
                    viz_result = self.create_visualizations(dataframe, chart_configs)
                    analysis_results["steps"]["visualizations"] = viz_result

            logger.info("full_analysis_complete", success=analysis_results["success"])
            return analysis_results

        except Exception as e:
            logger.error("full_analysis_failed", error=str(e))
            analysis_results["success"] = False
            analysis_results["error"] = str(e)
            return analysis_results

    def get_summary(self) -> Dict[str, Any]:
        """
        Get summary of loaded data and system status

        Returns:
            Dictionary with system summary
        """
        return {
            "loaded_tables": list(self.dataframes.keys()),
            "table_info": {
                name: {
                    "rows": len(df),
                    "columns": len(df.columns),
                    "schema": list(df.columns)
                }
                for name, df in self.dataframes.items()
            },
            "agents": {
                "sql_agent": "initialized",
                "insight_agent": "initialized",
                "visualization_agent": "initialized"
            },
            "output_directory": str(self.output_dir)
        }
