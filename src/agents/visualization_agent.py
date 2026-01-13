"""Visualization Agent for creating data visualizations"""
from typing import Dict, List, Any, Optional, Tuple
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
import base64
from io import BytesIO

from ..core.config import settings
from ..core.logging import logger


class VisualizationAgent:
    """Agent for creating data visualizations"""

    def __init__(self, output_dir: str = "outputs/visualizations"):
        """
        Initialize Visualization Agent

        Args:
            output_dir: Directory to save visualization files
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Set style
        sns.set_style("whitegrid")
        plt.rcParams['figure.figsize'] = (12, 6)

        logger.info("visualization_agent_initialized", output_dir=str(self.output_dir))

    def create_bar_chart(
        self,
        dataframe: pd.DataFrame,
        x_col: str,
        y_col: str,
        title: str,
        filename: Optional[str] = None,
        interactive: bool = False
    ) -> Dict[str, Any]:
        """
        Create a bar chart

        Args:
            dataframe: Data to visualize
            x_col: Column for x-axis
            y_col: Column for y-axis
            title: Chart title
            filename: Output filename (auto-generated if None)
            interactive: Use Plotly for interactive chart

        Returns:
            Dictionary with file path and metadata
        """
        logger.info("creating_bar_chart", title=title, interactive=interactive)

        try:
            if interactive:
                fig = px.bar(
                    dataframe,
                    x=x_col,
                    y=y_col,
                    title=title,
                    labels={x_col: x_col, y_col: y_col}
                )
                return self._save_plotly_chart(fig, filename or "bar_chart.html")
            else:
                plt.figure(figsize=(12, 6))
                plt.bar(dataframe[x_col], dataframe[y_col])
                plt.xlabel(x_col)
                plt.ylabel(y_col)
                plt.title(title)
                plt.xticks(rotation=45, ha='right')
                plt.tight_layout()
                return self._save_matplotlib_chart(filename or "bar_chart.png")

        except Exception as e:
            logger.error("bar_chart_creation_failed", error=str(e))
            raise

    def create_line_chart(
        self,
        dataframe: pd.DataFrame,
        x_col: str,
        y_col: str,
        title: str,
        filename: Optional[str] = None,
        interactive: bool = False
    ) -> Dict[str, Any]:
        """
        Create a line chart

        Args:
            dataframe: Data to visualize
            x_col: Column for x-axis
            y_col: Column for y-axis
            title: Chart title
            filename: Output filename
            interactive: Use Plotly for interactive chart

        Returns:
            Dictionary with file path and metadata
        """
        logger.info("creating_line_chart", title=title)

        try:
            if interactive:
                fig = px.line(
                    dataframe,
                    x=x_col,
                    y=y_col,
                    title=title,
                    markers=True
                )
                return self._save_plotly_chart(fig, filename or "line_chart.html")
            else:
                plt.figure(figsize=(12, 6))
                plt.plot(dataframe[x_col], dataframe[y_col], marker='o')
                plt.xlabel(x_col)
                plt.ylabel(y_col)
                plt.title(title)
                plt.xticks(rotation=45, ha='right')
                plt.grid(True, alpha=0.3)
                plt.tight_layout()
                return self._save_matplotlib_chart(filename or "line_chart.png")

        except Exception as e:
            logger.error("line_chart_creation_failed", error=str(e))
            raise

    def create_scatter_plot(
        self,
        dataframe: pd.DataFrame,
        x_col: str,
        y_col: str,
        title: str,
        color_col: Optional[str] = None,
        filename: Optional[str] = None,
        interactive: bool = False
    ) -> Dict[str, Any]:
        """
        Create a scatter plot

        Args:
            dataframe: Data to visualize
            x_col: Column for x-axis
            y_col: Column for y-axis
            title: Chart title
            color_col: Column for color coding
            filename: Output filename
            interactive: Use Plotly for interactive chart

        Returns:
            Dictionary with file path and metadata
        """
        logger.info("creating_scatter_plot", title=title)

        try:
            if interactive:
                fig = px.scatter(
                    dataframe,
                    x=x_col,
                    y=y_col,
                    color=color_col,
                    title=title
                )
                return self._save_plotly_chart(fig, filename or "scatter_plot.html")
            else:
                plt.figure(figsize=(12, 6))
                if color_col:
                    sns.scatterplot(data=dataframe, x=x_col, y=y_col, hue=color_col)
                else:
                    plt.scatter(dataframe[x_col], dataframe[y_col])
                plt.xlabel(x_col)
                plt.ylabel(y_col)
                plt.title(title)
                plt.tight_layout()
                return self._save_matplotlib_chart(filename or "scatter_plot.png")

        except Exception as e:
            logger.error("scatter_plot_creation_failed", error=str(e))
            raise

    def create_heatmap(
        self,
        dataframe: pd.DataFrame,
        title: str,
        filename: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Create a correlation heatmap

        Args:
            dataframe: Data to visualize (numeric columns only)
            title: Chart title
            filename: Output filename

        Returns:
            Dictionary with file path and metadata
        """
        logger.info("creating_heatmap", title=title)

        try:
            # Select only numeric columns
            numeric_df = dataframe.select_dtypes(include=['number'])

            if numeric_df.empty:
                raise ValueError("No numeric columns found for correlation heatmap")

            plt.figure(figsize=(12, 10))
            correlation = numeric_df.corr()
            sns.heatmap(
                correlation,
                annot=True,
                fmt='.2f',
                cmap='coolwarm',
                center=0,
                square=True
            )
            plt.title(title)
            plt.tight_layout()
            return self._save_matplotlib_chart(filename or "heatmap.png")

        except Exception as e:
            logger.error("heatmap_creation_failed", error=str(e))
            raise

    def create_histogram(
        self,
        dataframe: pd.DataFrame,
        column: str,
        title: str,
        bins: int = 30,
        filename: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Create a histogram

        Args:
            dataframe: Data to visualize
            column: Column to create histogram for
            title: Chart title
            bins: Number of bins
            filename: Output filename

        Returns:
            Dictionary with file path and metadata
        """
        logger.info("creating_histogram", title=title, column=column)

        try:
            plt.figure(figsize=(12, 6))
            plt.hist(dataframe[column].dropna(), bins=bins, edgecolor='black', alpha=0.7)
            plt.xlabel(column)
            plt.ylabel('Frequency')
            plt.title(title)
            plt.grid(True, alpha=0.3)
            plt.tight_layout()
            return self._save_matplotlib_chart(filename or "histogram.png")

        except Exception as e:
            logger.error("histogram_creation_failed", error=str(e))
            raise

    def create_pie_chart(
        self,
        dataframe: pd.DataFrame,
        values_col: str,
        names_col: str,
        title: str,
        filename: Optional[str] = None,
        interactive: bool = False
    ) -> Dict[str, Any]:
        """
        Create a pie chart

        Args:
            dataframe: Data to visualize
            values_col: Column with values
            names_col: Column with labels
            title: Chart title
            filename: Output filename
            interactive: Use Plotly for interactive chart

        Returns:
            Dictionary with file path and metadata
        """
        logger.info("creating_pie_chart", title=title)

        try:
            if interactive:
                fig = px.pie(
                    dataframe,
                    values=values_col,
                    names=names_col,
                    title=title
                )
                return self._save_plotly_chart(fig, filename or "pie_chart.html")
            else:
                plt.figure(figsize=(10, 10))
                plt.pie(
                    dataframe[values_col],
                    labels=dataframe[names_col],
                    autopct='%1.1f%%',
                    startangle=90
                )
                plt.title(title)
                plt.axis('equal')
                plt.tight_layout()
                return self._save_matplotlib_chart(filename or "pie_chart.png")

        except Exception as e:
            logger.error("pie_chart_creation_failed", error=str(e))
            raise

    def create_time_series(
        self,
        dataframe: pd.DataFrame,
        date_col: str,
        value_col: str,
        title: str,
        filename: Optional[str] = None,
        interactive: bool = False
    ) -> Dict[str, Any]:
        """
        Create a time series visualization

        Args:
            dataframe: Data to visualize
            date_col: Column with dates
            value_col: Column with values
            title: Chart title
            filename: Output filename
            interactive: Use Plotly for interactive chart

        Returns:
            Dictionary with file path and metadata
        """
        logger.info("creating_time_series", title=title)

        try:
            # Ensure date column is datetime
            df = dataframe.copy()
            df[date_col] = pd.to_datetime(df[date_col])
            df = df.sort_values(date_col)

            if interactive:
                fig = px.line(
                    df,
                    x=date_col,
                    y=value_col,
                    title=title,
                    markers=True
                )
                return self._save_plotly_chart(fig, filename or "time_series.html")
            else:
                plt.figure(figsize=(14, 6))
                plt.plot(df[date_col], df[value_col], marker='o', linewidth=2)
                plt.xlabel(date_col)
                plt.ylabel(value_col)
                plt.title(title)
                plt.xticks(rotation=45, ha='right')
                plt.grid(True, alpha=0.3)
                plt.tight_layout()
                return self._save_matplotlib_chart(filename or "time_series.png")

        except Exception as e:
            logger.error("time_series_creation_failed", error=str(e))
            raise

    def _save_matplotlib_chart(self, filename: str) -> Dict[str, Any]:
        """Save matplotlib chart and return metadata"""
        filepath = self.output_dir / filename
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        plt.close()

        logger.info("chart_saved", filepath=str(filepath))

        return {
            "success": True,
            "filepath": str(filepath),
            "filename": filename,
            "type": "static"
        }

    def _save_plotly_chart(self, fig: go.Figure, filename: str) -> Dict[str, Any]:
        """Save Plotly chart and return metadata"""
        filepath = self.output_dir / filename
        fig.write_html(str(filepath))

        logger.info("interactive_chart_saved", filepath=str(filepath))

        return {
            "success": True,
            "filepath": str(filepath),
            "filename": filename,
            "type": "interactive"
        }

    def get_chart_as_base64(self, filepath: str) -> str:
        """
        Get chart as base64 encoded string for API responses

        Args:
            filepath: Path to the chart file

        Returns:
            Base64 encoded string
        """
        with open(filepath, 'rb') as f:
            return base64.b64encode(f.read()).decode('utf-8')

    def run(
        self,
        chart_type: str,
        dataframe: pd.DataFrame,
        config: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Create visualization based on type and configuration

        Args:
            chart_type: Type of chart (bar, line, scatter, etc.)
            dataframe: Data to visualize
            config: Chart configuration parameters

        Returns:
            Dictionary with result and metadata
        """
        logger.info("creating_visualization", chart_type=chart_type)

        try:
            chart_methods = {
                'bar': self.create_bar_chart,
                'line': self.create_line_chart,
                'scatter': self.create_scatter_plot,
                'heatmap': self.create_heatmap,
                'histogram': self.create_histogram,
                'pie': self.create_pie_chart,
                'timeseries': self.create_time_series
            }

            if chart_type not in chart_methods:
                raise ValueError(f"Unsupported chart type: {chart_type}")

            method = chart_methods[chart_type]
            result = method(dataframe, **config)

            return {
                "success": True,
                "chart_type": chart_type,
                **result
            }

        except Exception as e:
            logger.error("visualization_failed", error=str(e), chart_type=chart_type)
            return {
                "success": False,
                "chart_type": chart_type,
                "error": str(e)
            }
