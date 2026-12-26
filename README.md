BookSphere

Automated Book Data Extraction & Collection System

Project Overview

BookSphere is a Python-based web scraping project that automatically collects book information from the Books to Scrape website.

It extracts structured information from multiple pages and exports the collected data into CSV and JSON files.

Technologies Used

- Python 3
- Requests
- BeautifulSoup4
- CSV
- JSON
- Logging

Features

- Automated web scraping
- Multi-page pagination
- HTML parsing
- Custom User-Agent headers
- Retry and exception handling
- CSV data export
- JSON data export
- Logging system

Data Collected

- Book Title
- Price
- Rating
- Availability
- Category
- Product URL
- Page Number

Project Results

- Total records collected: 200
- Pages successfully scraped: 10
- CSV output: output/books.csv
- JSON output: output/books.json

Installation

Install the required packages:

pip install -r requirements.txt

How to Run

python scraper.py

Output Files

The scraper automatically generates:

- output/books.csv
- output/books.json
- logs/scraper.log

Source Website

https://books.toscrape.com/

Project Purpose

Developed as a Python web scraping internship project to demonstrate automated data extraction, pagination, HTML parsing and structured data storage.