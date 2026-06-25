# Parental Legacy Analysis Platform

A full-stack application that analyzes parental life-factor contributions and generates personalized inheritance reports based on birth date rules.

The platform consists of:

* **Frontend:** React + Tailwind CSS Dashboard
* **Backend:** FastAPI REST API
* **Reporting:** Dynamic PDF Report Generation
* **Visualization:** Bar Charts and Pie Charts
* **Data Source:** Excel-based parental baseline data

---

# Overview

Parental Legacy Analysis evaluates the influence of maternal and paternal inheritance across seven core life factors.

The system allows users to:

1. Upload parental baseline data from Excel.
2. Analyze parental contribution distributions.
3. Generate personalized inheritance values using birth date rules.
4. Visualize results using charts and summaries.
5. Download a comprehensive PDF report.

---

# Key Features

## Frontend Features

* Built with React and Tailwind CSS
* Clean and responsive dashboard
* Excel file upload interface
* Birth date selection and generation workflow
* Dynamic API integration with FastAPI backend
* Interactive Mother vs Father comparison charts
* Factor-wise contribution table
* Summary statistics display
* PDF report download
* Mobile and desktop friendly UI

⭐ **Bonus:** Includes a simple React dashboard that allows users to input a birth date, call backend endpoints, and dynamically display generated charts and analysis results.

---

## Backend Features

* FastAPI REST API
* Excel file upload and parsing
* Baseline analysis engine
* Birth date–based inheritance generation
* Decimal-based precision calculations
* Dynamic chart generation
* PDF report generation
* Swagger API documentation
* CORS support for frontend integration

---

# Technology Stack

## Frontend

* React
* Tailwind CSS
* Axios
* Recharts
* React Hooks

## Backend

* FastAPI
* Python
* Pandas
* Decimal
* OpenPyXL
* Matplotlib
* ReportLab

---

# Life Factors

The analysis is performed across the following seven factors:

| # | Life Factor             |
| - | ----------------------- |
| 1 | Genetic Inheritance     |
| 2 | Constitutional Vitality |
| 3 | Mental Patterns         |
| 4 | Intellectual Capacity   |
| 5 | Emotional Foundation    |
| 6 | Spiritual Lineage       |
| 7 | Soul Connections        |

---

# Frontend Setup

## Prerequisites

* Node.js 18+
* npm

## Installation

```bash
cd frontend

npm install
```

## Run Development Server

```bash
npm run dev
```

or

```bash
npm start
```

Application will be available at:

```text
http://localhost:3000
```

---

## Frontend Configuration

Configure the backend API URL:

```javascript
export const API_BASE = "http://localhost:8000";
```

For production:

```javascript
export const API_BASE = "https://your-api-domain.com";
```

---

# Backend Setup

## Prerequisites

* Python 3.10+
* pip

## Installation

```bash
cd backend

pip install -r requirements.txt
```

## Run Server

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

API will be available at:

```text
http://localhost:8000
```

---

# API Documentation

Interactive Swagger Documentation:

```text
http://localhost:8000/docs
```

ReDoc Documentation:

```text
http://localhost:8000/redoc
```

---

# API Endpoints

| Method | Endpoint   | Description                                 |
| ------ | ---------- | ------------------------------------------- |
| POST   | /upload    | Upload Excel file and parse baseline data   |
| GET    | /analyze   | Analyze uploaded baseline data              |
| POST   | /generate  | Generate inheritance values from birth date |
| GET    | /visualize | Generate chart visualizations               |
| GET    | /report    | Download complete PDF report                |

---

# Upload Excel File

### Endpoint

```http
POST /upload
```

### Description

Uploads and parses parental baseline data from an Excel file.

### Request

```text
multipart/form-data
file: .xlsx
```

---

# Analyze Baseline Data

### Endpoint

```http
GET /analyze
```

### Description

Validates uploaded data and returns structured parental comparisons.

---

# Generate Personalized Analysis

### Endpoint

```http
POST /generate
```

### Request Payload

```json
{
  "birthDate": "1995-04-12"
}
```

### Sample Response

```json
{
  "status": "success",
  "birth_date": "1995-04-12",
  "day": 12,
  "rule": "Father values higher (even date)",
  "mother_total": 48.712,
  "father_total": 51.288,
  "grand_total": 100.000,
  "factors": {
    "Genetic Inheritance": {
      "mother": 9.821,
      "father": 11.130,
      "total": 20.951,
      "higher": "Father"
    }
  }
}
```

---

# Generate Charts

### Endpoint

```http
GET /visualize
```

### Description

Returns Base64-encoded chart images:

* Bar Chart
* Pie Chart

---

# Download PDF Report

### Endpoint

```http
GET /report
```

### Description

Generates and downloads the complete parental legacy analysis report.

---

# Birth Date Rules

The dominant parent is determined using the day component of the birth date.

| Birth Day | Dominant Parent |
| --------- | --------------- |
| Odd Day   | Mother          |
| Even Day  | Father          |

### Examples

| Birth Date | Dominant Parent |
| ---------- | --------------- |
| 1995-04-11 | Mother          |
| 1995-04-12 | Father          |
| 1995-04-27 | Mother          |
| 1995-04-30 | Father          |

---

# Dominance Constraint

For every generated life factor:

### Odd Date

```text
Mother > Father
```

### Even Date

```text
Father > Mother
```

This rule is strictly enforced across all seven life factors.

---

# Precision Handling

The platform uses Python's `decimal.Decimal` module to ensure mathematical accuracy.

### Guaranteed Conditions

```text
Mother Total + Father Total = 100.000
```

### Precision Strategy

1. Decimal arithmetic throughout the calculation pipeline.
2. Values rounded to 3 decimal places using `ROUND_HALF_UP`.
3. Residual difference calculated after rounding.
4. Residual assigned to the largest value in the dominant parent group.

### Example

```text
Mother Total = 48.712
Father Total = 51.287

Combined Total = 99.999

Residual = 0.001

Residual added to dominant value

Final Total = 100.000
```

---

# Report Contents

The generated PDF report includes:

* Executive Summary
* Mother vs Father Analysis
* Factor-wise Breakdown
* Birth Date Interpretation
* Statistical Overview
* Bar Chart Visualization
* Pie Chart Visualization
* Dominance Insights
* Personalized Results Summary

---

# Example Workflow

### Step 1

Upload Excel baseline data.

### Step 2

Run baseline analysis.

### Step 3

Select a birth date.

Example:

```text
12-Apr-1995
```

### Step 4

Generate personalized inheritance values.

### Step 5

Review charts and factor analysis.

### Step 6

Download the PDF report.

---

# Running the Complete Application

### Start Backend

```bash
cd backend

uvicorn main:app --reload --port 8000
```

### Start Frontend

```bash
cd frontend

npm install
npm run dev
```

### Open Application

```text
Frontend: http://localhost:3000

Backend:  http://localhost:8000

Swagger:  http://localhost:8000/docs
```

---

# Future Enhancements

* User Authentication
* Report History
* Export to Excel
* Multi-language Support
* Cloud Storage Integration
* AI-generated Insights
* Advanced Analytics Dashboard
* Role-Based Access Control

---

# License

Private/Internal Project

Copyright © Parental Legacy Analysis Platform.
