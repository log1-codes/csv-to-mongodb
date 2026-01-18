# MongoDB CSV Data Importer

Import CSV files into MongoDB collections with a single command.

## Quick Start (Docker)

The easiest way to run this tool - no Python installation required.

### 1. Setup

```bash
# Clone the repository
git clone https://github.com/log1-codes/csv-to-mongodb.git
cd  csv-to-mongodb

# Add your CSV files to the Data folder
cp /path/to/your/*.csv Data/

# Configure MongoDB connection
echo "mongourl = mongodb+srv://user:password@cluster.mongodb.net/" > text.txt
```

### 2. Run with Docker

```bash
docker compose run --rm importer
```

That's it! Your CSVs will be imported into MongoDB.

---

## Manual Setup (Python)

If you prefer running without Docker:

```bash
cd code
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

---

## Project Structure

```
├── Data/                  # Place your CSV files here
├── code/
│   ├── main.py           # Import script
│   └── requirements.txt  # Python dependencies
├── text.txt              # MongoDB connection URI
├── docker-compose.yml    # Docker configuration
└── Dockerfile            # Docker image definition
```

## Configuration

| Setting | Location | Description |
|---------|----------|-------------|
| MongoDB URI | `text.txt` | Format: `mongourl = mongodb+srv://...` |
| Database Name | `code/main.py` | Default: `amithos_articles` |
| Batch Size | `code/main.py` | Default: `1000` records per insert |

## Features

- **Batch Processing** - Handles large CSV files efficiently
- **Auto Collection Naming** - CSV filename becomes collection name
- **Skip Duplicates** - Won't re-import existing data
- **Progress Logging** - Real-time import status

## License

MIT
