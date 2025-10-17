# Infrahub Streamlit Data Viewer

A Streamlit application to view data from Infrahub, specifically displaying OrganizationTenant and AciEndpointGroup information.

## Features

- **Organization Tenants**: View customer/tenant information including name, internal ID, shortname, and affiliation status
- **ACI Endpoint Groups**: View network configuration data including EPG names, VLAN IDs, and bridge domain relationships
- **Live Data**: Fetches real-time data from Infrahub using the Infrahub SDK
- **Clean Interface**: Tabbed layout with data displayed in sortable tables

## Prerequisites

1. Infrahub instance running and accessible
2. Python 3.11 or higher
3. Dependencies installed (handled by uv sync)

## Installation

From the repository root:

```bash
# Install dependencies
uv sync --all-packages

# Activate virtual environment
source .venv/bin/activate
```

## Running the App

### Option 1: Using Docker Compose (Recommended)

The easiest way to run the app is using Docker Compose, which will start Infrahub and the Streamlit app together:

```bash
# Start all services including the Streamlit app
invoke start

# Load schemas and data
invoke load

# Access the app at http://localhost:8501
```

The `docker-compose.override.yml` file automatically configures:
- The Streamlit app on port 8501
- Connection to Infrahub server
- Custom image with the app module included

### Option 2: Running Locally

Set the `INFRAHUB_ADDRESS` environment variable to point to your Infrahub instance:

```bash
export INFRAHUB_ADDRESS=http://localhost:8000
streamlit run app/app.py
```

### Default Behavior

If `INFRAHUB_ADDRESS` is not set, the app will default to `http://localhost:8000`.

## Usage

1. Start the Streamlit app using the command above
2. The app will open in your default web browser (usually at http://localhost:8501)
3. Use the tabs to switch between Organization Tenants and ACI Endpoint Groups
4. Click "Refresh Data" in the sidebar to reload data from Infrahub
5. Tables are sortable - click column headers to sort

## Configuration

The app connects to Infrahub using these settings:

- **Default Address**: `http://localhost:8000`
- **Default Branch**: `main`
- **Connection Info**: Displayed in the sidebar

To change the Infrahub address, set the `INFRAHUB_ADDRESS` environment variable before running the app.

## Development

The app structure:

```
app/
├── __init__.py         # Package init
├── app.py              # Main Streamlit application
├── infrahub.py         # Infrahub SDK helper functions
└── README.md           # This file
```

Key functions in `infrahub.py`:
- `get_client()`: Returns cached Infrahub client
- `get_all_nodes()`: Fetches all nodes of a specific kind
- `filter_nodes()`: Filters nodes with specific criteria

## Troubleshooting

**Connection Error**: Ensure Infrahub is running and accessible at the configured address.

**No Data Displayed**: Check that:
- Schemas are loaded (`invoke load-schema`)
- Data objects exist in Infrahub (`invoke load`)
- You're connected to the correct branch (default is `main`)

**Module Import Errors**: Ensure all dependencies are installed with `uv sync --all-packages`
