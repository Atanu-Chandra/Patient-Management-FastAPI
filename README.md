# 🏥 Patient Management System API

A lightweight RESTful API built with **FastAPI** and **Pydantic V2** to manage patient health records, calculate BMI metrics automatically, and perform CRUD operations with file-based persistence.

---

## 🚀 Features

- **Full CRUD Support**: Create, view, retrieve by ID, update, and delete patient records.
- **Automated Health Metrics**: Computes **BMI** and diagnostic **verdict** dynamically upon creation or update.
- **Strict Data Validation**:
  - Email domain restrictions (`@gmail.com`, `@yahoo.com`, `@outlook.com`).
  - Emergency contact mandatory for patients aged 60+.
  - Positive numeric boundaries on age, height, and weight.
- **Sorting & Filtering**: Dynamic multi-field sorting (`asc`/`desc`) across core patient attributes and calculated metrics.
- **Interactive API Documentation**: Auto-generated Swagger UI and ReDoc.

---

## 🛠️ Tech Stack

- **Framework**: FastAPI
- **Data Validation & Serialization**: Pydantic V2
- **Server**: Uvicorn
- **Storage**: JSON file-based storage (`patients.json`)

---

## 📦 Getting Started

### 1. Clone the Repository
```bash
git clone [https://github.com/](https://github.com/)<your-username>/<your-repo-name>.git
cd <your-repo-name>