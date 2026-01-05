# Riwi_analytics

I read the repository content, but I was unable to load the specific content of the `.ipynb` notebook files directly from GitHub's interface. The repository contains multiple files, but the details of their code and logic are not displayed in the URL content provided.

Based on the file names and commit messages, here is a README.md for the repository in English, crafted from the available information.

***

# Riwi Analytics

## Project Overview

This repository contains a data analytics project focused on building a pipeline for processing sales data. The project encompasses the full workflow from data extraction and cleaning (ETL) to database management, querying, and visualization.

The core work is documented in Jupyter Notebooks (`.ipynb` files), which make up 98% of the repository's code.

## Repository Structure

| File/Folder | Purpose |
| :--- | :--- |
| `cleaner.ipynb` | The main notebook for data cleaning, ETL processes, and visualization tasks. |
| `loader_seeders.ipynb` | A notebook dedicated to loading data and creating database seeders. |
| `data_cleaner.py` | A Python script likely containing functions for data cleaning. |
| `Consultas_basicas_intermedias.sql` | An SQL file with basic and intermediate queries for data analysis. |
| `DDL` | A file containing Data Definition Language (SQL) commands to create the database schema (tables, relationships). |
| `Dashboard.pbix` | A Power BI dashboard file for interactive data visualization. |
| `requeriments.txt` | Lists the Python dependencies required for the project. |
| `.gitignore` | Specifies files and folders to be ignored by Git version control. |

## Project Workflow

The project appears to follow a standard data analytics pipeline:

1.  **Data Preparation & ETL**: The process begins in `cleaner.ipynb` and `data_cleaner.py`, where raw data is cleaned, transformed, and prepared for loading.
2.  **Database Operations**: The `DDL` file defines the database structure, while `loader_seeders.ipynb` handles populating the database with the cleaned data.
3.  **Analysis & Querying**: SQL queries in `Consultas_basicas_intermedias.sql` are used to extract insights and perform analysis on the stored data.
4.  **Visualization & Reporting**: Finally, insights are communicated through an interactive dashboard built in Power BI (`Dashboard.pbix`).

## Getting Started

### Prerequisites

*   **Python 3.x** with packages listed in `requeriments.txt`.
*   **A SQL Database** (e.g., PostgreSQL, MySQL) to run the DDL and queries.
*   **Power BI Desktop** (optional, to view or edit the `.pbix` dashboard).

### Installation

1.  Clone the repository:
    ```bash
    git clone https://github.com/AndresJPF/Riwi_analytics.git
    ```
2.  Navigate to the project directory and install Python dependencies:
    ```bash
    pip install -r requeriments.txt
    ```

### Usage

The recommended way to explore this project is to open and run the Jupyter Notebooks in order:

1.  Examine `cleaner.ipynb` to understand the data cleaning and transformation logic.
2.  Review `loader_seeders.ipynb` to see how data is loaded into the database.
3.  Execute the SQL scripts (`DDL` then `Consultas_basicas_intermedias.sql`) in your database to set up the schema and run analytical queries.
4.  Open `Dashboard.pbix` in Power BI to view the final data visualizations.

## Technical Notes

*   The project is primarily implemented in **Python** using Jupyter Notebooks for an interactive, exploratory workflow.
*   **SQL** is used for defining the data model and for analytical querying.
*   **Power BI** serves as the business intelligence and visualization layer.

## Contributing

As this is a personal project repository, contributions are not currently being accepted.

I hope this README provides a clear overview of the Riwi Analytics repository. To gain a deeper understanding of the specific data transformations, business logic, and visualizations, you would need to open and examine the Jupyter Notebook (`.ipynb`) files locally on your machine.