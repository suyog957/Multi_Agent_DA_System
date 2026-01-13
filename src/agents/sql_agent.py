"""SQL Agent for generating SQL queries from natural language"""
import re
from typing import Dict, List, Any
import pandas as pd
import pandasql as psql
from phi.agent import Agent
from phi.model.groq import Groq

from ..core.config import settings
from ..core.logging import logger


class SQLAgent:
    """Agent for converting natural language queries to SQL and executing them"""

    def __init__(self, model_id: str = None, temperature: float = None):
        """
        Initialize SQL Agent

        Args:
            model_id: LLM model to use (defaults to settings)
            temperature: Temperature for LLM (defaults to settings)
        """
        self.model_id = model_id or settings.default_llm_model
        self.temperature = temperature or settings.llm_temperature

        # Initialize the Groq agent
        self.agent = Agent(
            model=Groq(
                id=self.model_id,
                api_key=settings.groq_api_key
            ),
            description="Expert SQL assistant for data analysis",
            instructions=[
                "Generate optimized SQL queries from natural language",
                "Use proper JOIN operations when needed",
                "Ensure queries are compatible with SQLite/pandasql",
                "Return only the SQL query without explanations"
            ]
        )

        logger.info(
            "sql_agent_initialized",
            model=self.model_id,
            temperature=self.temperature
        )

    def generate_sql_query(
        self,
        natural_language_query: str,
        table_schemas: Dict[str, List[str]]
    ) -> str:
        """
        Generate SQL query from natural language

        Args:
            natural_language_query: User's question in natural language
            table_schemas: Dictionary mapping table names to column lists

        Returns:
            Generated SQL query as string
        """
        logger.info(
            "generating_sql_query",
            query=natural_language_query,
            tables=list(table_schemas.keys())
        )

        # Format table schemas for AI input
        schema_info = "\n".join([
            f"Table `{name}`: Columns -> {', '.join(columns)}"
            for name, columns in table_schemas.items()
        ])

        prompt = f"""
You are an expert SQL assistant. Convert the following natural language request into a valid SQL query.
The database contains multiple tables with relationships inferred from common columns.

Information about the dataset:
{schema_info}

The user request is: "{natural_language_query}"

Generate an optimized SQL query with proper JOIN operations if needed.
Return ONLY the SQL query wrapped in ```sql ``` code blocks, nothing else.
Ensure the query is compatible with SQLite syntax.
"""

        try:
            response = self.agent.run(prompt)
            sql_query = response.content

            # Extract SQL from code blocks
            sql_match = re.search(r"```sql\s*(.*?)\s*```", sql_query, re.DOTALL)
            if sql_match:
                sql_query = sql_match.group(1).strip()

            # Clean up query for SQLite/pandasql compatibility
            sql_query = self._make_sqlite_compatible(sql_query)

            logger.info("sql_query_generated", query_length=len(sql_query))
            return sql_query

        except Exception as e:
            logger.error("sql_generation_failed", error=str(e))
            raise

    def _make_sqlite_compatible(self, sql_query: str) -> str:
        """
        Convert SQL query to be compatible with SQLite/pandasql

        Args:
            sql_query: Original SQL query

        Returns:
            SQLite-compatible SQL query
        """
        # Replace DATE_FORMAT with strftime
        sql_query = re.sub(
            r"DATE_FORMAT\s*\(\s*([^,]+)\s*,\s*'%Y-%m'\s*\)",
            r"strftime('%Y-%m', \1)",
            sql_query
        )

        # Replace EXTRACT(MONTH FROM ...) with strftime
        sql_query = re.sub(
            r"EXTRACT\s*\(\s*MONTH\s+FROM\s+([^)]+)\)",
            r"strftime('%m', \1)",
            sql_query
        )

        # Replace EXTRACT(YEAR FROM ...) with strftime
        sql_query = re.sub(
            r"EXTRACT\s*\(\s*YEAR\s+FROM\s+([^)]+)\)",
            r"strftime('%Y', \1)",
            sql_query
        )

        return sql_query

    def execute_query(
        self,
        sql_query: str,
        dataframes: Dict[str, pd.DataFrame]
    ) -> pd.DataFrame:
        """
        Execute SQL query on pandas DataFrames

        Args:
            sql_query: SQL query to execute
            dataframes: Dictionary mapping table names to DataFrames

        Returns:
            Result DataFrame
        """
        logger.info("executing_sql_query", tables=list(dataframes.keys()))

        try:
            # Create local variables for each dataframe
            local_vars = {name: df for name, df in dataframes.items()}

            # Execute query using pandasql
            result_df = psql.sqldf(sql_query, local_vars)

            logger.info(
                "query_executed_successfully",
                result_rows=len(result_df),
                result_columns=len(result_df.columns)
            )

            return result_df

        except Exception as e:
            logger.error("query_execution_failed", error=str(e), query=sql_query)
            raise

    def run(
        self,
        natural_language_query: str,
        table_schemas: Dict[str, List[str]],
        dataframes: Dict[str, pd.DataFrame]
    ) -> Dict[str, Any]:
        """
        Generate and execute SQL query from natural language

        Args:
            natural_language_query: User's question in natural language
            table_schemas: Dictionary mapping table names to column lists
            dataframes: Dictionary mapping table names to DataFrames

        Returns:
            Dictionary with query, result DataFrame, and metadata
        """
        try:
            # Generate SQL query
            sql_query = self.generate_sql_query(natural_language_query, table_schemas)

            # Execute query
            result_df = self.execute_query(sql_query, dataframes)

            return {
                "success": True,
                "query": natural_language_query,
                "sql": sql_query,
                "result": result_df,
                "rows": len(result_df),
                "columns": list(result_df.columns)
            }

        except Exception as e:
            logger.error("sql_agent_run_failed", error=str(e))
            return {
                "success": False,
                "query": natural_language_query,
                "error": str(e)
            }
