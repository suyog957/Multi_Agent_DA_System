#!/usr/bin/env python3
"""
Example script demonstrating how to use the Multi-Agent Data Analysis System
"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.orchestrator import MultiAgentOrchestrator
import pandas as pd


def main():
    """Run example analysis"""

    # Initialize orchestrator
    print("Initializing Multi-Agent Orchestrator...")
    orchestrator = MultiAgentOrchestrator(output_dir="outputs/example")

    # Example 1: Create sample data
    print("\n1. Creating sample data...")
    sample_data = pd.DataFrame({
        'product': ['Laptop', 'Mouse', 'Keyboard', 'Monitor', 'Laptop', 'Mouse'],
        'sales': [1200, 25, 75, 300, 1500, 30],
        'quantity': [2, 5, 3, 1, 3, 6],
        'region': ['North', 'South', 'East', 'West', 'North', 'South']
    })

    # Load data
    result = orchestrator.load_data(
        data_sources={'sales': sample_data},
        source_type='dataframe'
    )
    print(f"Data loaded: {result['success']}")

    # Example 2: Query data with natural language
    print("\n2. Querying data with natural language...")
    query_result = orchestrator.query_data(
        "What are the total sales for each product?",
        execute=True
    )

    if query_result['success']:
        print(f"Generated SQL: {query_result['sql']}")
        print(f"\nQuery Results:")
        print(query_result['result'])
    else:
        print(f"Query failed: {query_result.get('error')}")

    # Example 3: Generate insights
    print("\n3. Generating business insights...")
    insights_result = orchestrator.generate_insights(
        table_name='sales',
        num_questions=3
    )

    if insights_result['success']:
        print("Generated Insights:")
        for question, insight in insights_result['insights'].items():
            print(f"\nQ: {question}")
            print(f"A: {insight}")
    else:
        print(f"Insight generation failed: {insights_result.get('error')}")

    # Example 4: Create visualizations
    print("\n4. Creating visualizations...")
    chart_configs = [
        {
            'type': 'bar',
            'x_col': 'product',
            'y_col': 'sales',
            'title': 'Sales by Product'
        }
    ]

    viz_result = orchestrator.create_visualizations(sample_data, chart_configs)

    if viz_result['success']:
        print(f"Created {viz_result['successful_charts']} visualizations")
        for chart in viz_result['charts']:
            if chart['success']:
                print(f"  - {chart['filename']}")
    else:
        print("Visualization creation failed")

    # Example 5: Run full analysis
    print("\n5. Running full analysis workflow...")
    full_result = orchestrator.run_full_analysis(
        table_name='sales',
        generate_insights=True,
        create_visualizations=True,
        num_insights=2
    )

    if full_result['success']:
        print("Full analysis completed successfully!")
        print(f"Timestamp: {full_result['timestamp']}")
    else:
        print(f"Full analysis failed: {full_result.get('error')}")

    # Get summary
    print("\n6. System Summary:")
    summary = orchestrator.get_summary()
    print(f"Loaded Tables: {summary['loaded_tables']}")
    print(f"Agents Status: {summary['agents']}")


if __name__ == "__main__":
    print("=" * 60)
    print("Multi-Agent Data Analysis System - Example Usage")
    print("=" * 60)
    main()
    print("\n" + "=" * 60)
    print("Example completed!")
    print("=" * 60)
