"""Insight Agent for generating business insights from data"""
from typing import Dict, List, Any, Optional
import pandas as pd
from phi.agent import Agent
from phi.model.groq import Groq

from ..core.config import settings
from ..core.logging import logger


class InsightAgent:
    """Agent for generating business insights and answering analytical questions"""

    def __init__(self, model_id: str = None, temperature: float = None):
        """
        Initialize Insight Agent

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
            description="Business intelligence analyst",
            instructions=[
                "Analyze data and provide actionable business insights",
                "Focus on trends, patterns, and anomalies",
                "Provide clear, concise answers based on data",
                "Suggest next steps or recommendations when appropriate"
            ]
        )

        logger.info(
            "insight_agent_initialized",
            model=self.model_id,
            temperature=self.temperature
        )

    def generate_questions(
        self,
        dataframe: pd.DataFrame,
        table_name: str,
        num_questions: int = 5
    ) -> List[str]:
        """
        Generate relevant business questions based on dataset schema

        Args:
            dataframe: DataFrame to analyze
            table_name: Name of the table/dataset
            num_questions: Number of questions to generate

        Returns:
            List of generated questions
        """
        logger.info(
            "generating_questions",
            table=table_name,
            num_questions=num_questions
        )

        # Get schema information
        columns = list(dataframe.columns)
        dtypes = {col: str(dtype) for col, dtype in dataframe.dtypes.items()}
        sample_data = dataframe.head(3).to_dict(orient='records')

        prompt = f"""
Based on the following dataset, generate {num_questions} insightful business questions that could be answered using this data.

Table: {table_name}
Columns: {', '.join(columns)}
Data Types: {dtypes}
Sample Data: {sample_data}

Generate questions that would provide valuable business insights, such as:
- Sales trends and patterns
- Customer behavior analysis
- Product performance
- Revenue optimization opportunities
- Operational efficiency

Return ONLY the questions, one per line, numbered.
"""

        try:
            response = self.agent.run(prompt)
            questions_text = response.content

            # Parse questions from response
            questions = []
            for line in questions_text.split('\n'):
                line = line.strip()
                # Remove numbering (1., 1), etc.)
                if line and any(line.startswith(f"{i}.") or line.startswith(f"{i})") for i in range(1, 20)):
                    # Remove the numbering prefix
                    question = line.split('.', 1)[-1].split(')', 1)[-1].strip()
                    if question:
                        questions.append(question)

            logger.info("questions_generated", count=len(questions))
            return questions[:num_questions]

        except Exception as e:
            logger.error("question_generation_failed", error=str(e))
            return []

    def generate_insight(
        self,
        question: str,
        dataframe: pd.DataFrame,
        context: Optional[str] = None
    ) -> str:
        """
        Generate business insight for a specific question

        Args:
            question: Business question to answer
            dataframe: DataFrame containing relevant data
            context: Optional additional context

        Returns:
            Generated insight as string
        """
        logger.info("generating_insight", question=question)

        # Prepare data summary
        data_summary = self._prepare_data_summary(dataframe)

        prompt = f"""
Analyze the following data and provide a clear, actionable business insight for the question.

Question: {question}

Data Summary:
{data_summary}

{f'Additional Context: {context}' if context else ''}

Provide a concise insight (2-3 sentences) that:
1. Directly answers the question
2. Highlights key findings or patterns
3. Suggests actionable recommendations if applicable

Response should be clear and business-focused.
"""

        try:
            response = self.agent.run(prompt)
            insight = response.content.strip()

            logger.info("insight_generated", insight_length=len(insight))
            return insight

        except Exception as e:
            logger.error("insight_generation_failed", error=str(e))
            return f"Unable to generate insight: {str(e)}"

    def _prepare_data_summary(self, dataframe: pd.DataFrame, max_rows: int = 20) -> str:
        """
        Prepare a concise summary of the dataframe for the LLM

        Args:
            dataframe: DataFrame to summarize
            max_rows: Maximum number of rows to include

        Returns:
            String summary of the data
        """
        summary_parts = []

        # Basic info
        summary_parts.append(f"Shape: {dataframe.shape[0]} rows × {dataframe.shape[1]} columns")
        summary_parts.append(f"Columns: {', '.join(dataframe.columns)}")

        # Numeric summary
        numeric_cols = dataframe.select_dtypes(include=['number']).columns
        if len(numeric_cols) > 0:
            summary_parts.append("\nNumeric Summary:")
            summary_parts.append(dataframe[numeric_cols].describe().to_string())

        # Sample data
        summary_parts.append(f"\nSample Data (first {min(max_rows, len(dataframe))} rows):")
        summary_parts.append(dataframe.head(max_rows).to_string())

        return "\n".join(summary_parts)

    def analyze_dataset(
        self,
        dataframe: pd.DataFrame,
        table_name: str,
        num_questions: int = 5
    ) -> Dict[str, Any]:
        """
        Perform complete analysis: generate questions and insights

        Args:
            dataframe: DataFrame to analyze
            table_name: Name of the table/dataset
            num_questions: Number of questions to generate and answer

        Returns:
            Dictionary with questions and insights
        """
        logger.info("analyzing_dataset", table=table_name)

        try:
            # Generate questions
            questions = self.generate_questions(dataframe, table_name, num_questions)

            # Generate insights for each question
            insights = {}
            for question in questions:
                insight = self.generate_insight(question, dataframe)
                insights[question] = insight

            logger.info("dataset_analysis_complete", num_insights=len(insights))

            return {
                "success": True,
                "table_name": table_name,
                "questions": questions,
                "insights": insights,
                "data_shape": dataframe.shape
            }

        except Exception as e:
            logger.error("dataset_analysis_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }

    def run(
        self,
        question: str,
        dataframe: pd.DataFrame,
        context: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate insight for a single question

        Args:
            question: Business question to answer
            dataframe: DataFrame containing relevant data
            context: Optional additional context

        Returns:
            Dictionary with question and insight
        """
        try:
            insight = self.generate_insight(question, dataframe, context)

            return {
                "success": True,
                "question": question,
                "insight": insight,
                "data_rows": len(dataframe)
            }

        except Exception as e:
            logger.error("insight_agent_run_failed", error=str(e))
            return {
                "success": False,
                "question": question,
                "error": str(e)
            }
