# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

This is an Infrahub repository initialized via `infrahubctl repository init`. It contains schemas, generators, queries, menus, and objects for managing infrastructure data using Infrahub (an infrastructure data management platform from OpsMill).

## Technology Stack

- **Python 3.11-3.13** with `uv` package manager
- **Infrahub SDK** for infrastructure data management
- **Docker Compose** for running Infrahub locally
- **Invoke** for task automation
- **GraphQL** for queries
- **Pytest** with `infrahub-testcontainers` for integration testing
- **Streamlit** for web-based data visualization

## Development Setup

```bash
# Install dependencies
uv sync --all-packages
source .venv/bin/activate

# Install dev dependencies (includes testing tools)
uv sync --extras dev
```

## Common Commands

### Starting and Managing Infrahub

```bash
invoke start          # Start Infrahub using Docker Compose
invoke stop           # Stop containers and remove networks
invoke destroy        # Stop and remove containers, networks, and volumes
invoke restart        # Restart all services (or specific: invoke restart --component=<name>)
```

### Loading Data into Infrahub

```bash
invoke load-schema    # Load schemas from schemas/
invoke load           # Load schema, menu, and objects in sequence
```

**Note:** The `load` task waits 5 seconds between loading schema/menu and objects to ensure convergence.

### Testing

```bash
# Run all tests
invoke test           # or: pytest tests

# Run integration tests specifically
pytest tests/integration

# Change Infrahub version for tests
export INFRAHUB_TESTING_IMAGE_VERSION=1.3.0
```

**Integration tests:** Spin up Infrahub and dependencies in Docker, load repository and schema.

### Code Quality

```bash
# Format code
invoke format         # Runs ruff format and ruff check --fix

# Lint code
invoke lint           # Runs yamllint, ruff check, and mypy
invoke lint-yaml      # yamllint only
invoke lint-ruff      # ruff check only
invoke lint-mypy      # mypy only (targets infrahub_sdk)
```

## Repository Structure

### Core Configuration

- **`.infrahub.yml`**: Defines schemas, menus, queries, and generator definitions for Infrahub
- **`repository.yml`**: Defines the CoreRepository object for Infrahub
- **`pyproject.toml`**: Python project configuration with ruff, mypy, and pytest settings
- **`Dockerfile`**: Builds custom Infrahub image with app module included
- **`docker-compose.override.yml`**: Extends docker-compose.yml to include Streamlit app service

### Directory Organization

- **`schemas/`**: Infrahub schema definitions (YAML)
  - Defines nodes, generics, attributes, relationships, and extensions
  - Key schemas: `aci.yml`, `device.yml`, `device_interface.yml`, `location.yml`, `organization.yml`, `vrf.yml`, `ipam.yml`, `dropdown.yml`

- **`generators/`**: Python generators for automated data manipulation
  - Must inherit from `InfrahubGenerator`
  - Registered in `.infrahub.yml` with query reference
  - Example: `vpc_interfaces.py` auto-assigns physical interfaces to VPC interfaces

- **`queries/`**: GraphQL queries (`.gql` files)
  - Used by generators to fetch data from Infrahub
  - Linked to generators via `.infrahub.yml`

- **`menus/`**: UI menu definitions for Infrahub frontend
  - YAML files defining menu structure

- **`objects/`**: Initial data objects to load into Infrahub
  - Organized by category (e.g., `00-Mix/`, `01-Organization/`, `02-Location/`, `03-Dcim/`)
  - Numbered prefixes control load order

- **`scripts/`**: Helper scripts (e.g., `example_script.py`)

- **`tests/`**: Test suite
  - `integration/`: Integration tests using `TestInfrahubDockerClient`

- **`app/`**: Streamlit web application
  - `app.py`: Main Streamlit application displaying OrganizationTenant and AciEndpointGroup data
  - `infrahub.py`: Helper functions for connecting to Infrahub
  - `README.md`: Documentation for running the Streamlit app

## Streamlit Application

The repository includes a Streamlit-based web application for visualizing Infrahub data.

### Running the Streamlit App

**Option 1: Using Docker Compose (Recommended)**

The repository includes a `docker-compose.override.yml` that automatically starts the Streamlit app alongside Infrahub:

```bash
# Start all services (Infrahub + Streamlit app)
invoke start

# Load schemas and data
invoke load

# Access the app at http://localhost:8501
```

**Option 2: Running Locally**

```bash
# Set Infrahub address (optional, defaults to http://localhost:8000)
export INFRAHUB_ADDRESS=http://localhost:8000

# Run the app
streamlit run app/app.py
```

The app will open in your browser at `http://localhost:8501`.

### Features

- **Organization Tenants Tab**: Displays all OrganizationTenant objects with name, internal ID, shortname, affiliation status, and description
- **ACI Endpoint Groups Tab**: Shows AciEndpointGroup objects with name, computed name, VLAN ID, bridge domain, and description
- **Refresh Button**: Clears cache and reloads data from Infrahub
- **Sidebar**: Shows connection information and app documentation

### App Architecture

The Streamlit app follows these patterns:

- Uses `InfrahubClientSync` for synchronous data fetching (required by Streamlit)
- Implements dependency injection with `fast-depends` for clean client management
- Caches the Infrahub client using `@st.cache_resource` for performance
- Uses `get_all_nodes()` helper to fetch all objects of a specific kind
- Displays data using pandas DataFrames with `st.dataframe()`

### Docker Setup

The repository uses a custom Docker setup to run the Streamlit app alongside Infrahub:

- **Dockerfile**: Builds a custom image based on the Infrahub base image, installs the `app` module using Poetry
- **docker-compose.override.yml**: Defines a `streamlit-app` service that:
  - Uses the custom image (shared with infrahub-server, task-worker, task-manager)
  - Exposes port 8501 for the Streamlit app
  - Automatically connects to `infrahub-server` via internal Docker network
  - Runs `streamlit run /opt/local/app/app.py` as the container command

When you run `invoke start`, Docker Compose automatically merges `docker-compose.yml` (downloaded from Infrahub) with `docker-compose.override.yml`, starting all services together.

## Architecture Notes

### Generators

Generators automatically manipulate data based on GraphQL query results:

1. Defined in `.infrahub.yml` with class name, file path, query, parameters, and targets
2. Must subclass `InfrahubGenerator` and implement `async def generate(self, data: dict)`
3. Access Infrahub client via `self.client`
4. Example use case: Auto-assigning available physical interfaces to VPC interfaces based on VPC domain membership

**Key pattern from `vpc_interfaces.py`:**
- Query fetches VPC interfaces with related devices/interfaces
- Generator logic filters available interfaces (not already assigned, correct status)
- Updates Infrahub objects using `add_relationships()` or direct attribute assignment + `save()`

### Schema Extensions

The `extensions` section in schema files extends existing Infrahub models with additional relationships (e.g., adding `vpc_interface` relationship to `InterfacePhysical`).

### Human-Friendly IDs and Display Labels

Schemas use `human_friendly_id` and `display_labels` to reference computed attributes like `computed_name__value` for better UX.

### Testing with Infrahub

- Tests inherit from `TestInfrahubDockerClient`
- Use fixtures: `default_branch`, `client`, `schemas`, `remote_repos_dir`, `root_directory`
- Integration tests load schemas and add local directory as a repository
- Breakpoints can pause tests while keeping containers active for debugging

## Infrahub Command Line Tool

The `infrahubctl` CLI is used for loading data:

```bash
infrahubctl schema load schemas/
infrahubctl menu load menus/
infrahubctl object load objects/
infrahubctl object load repository.yml
```

## Environment Variables

- `INFRAHUB_IMAGE_VER`: Set Infrahub Docker image version (default: latest)
- `INFRAHUB_TESTING_IMAGE_VERSION`: Set Infrahub version for tests (e.g., `1.3.0`)
- `INFRAHUB_ADDRESS`: Set Infrahub instance address for Streamlit app (default: `http://localhost:8000`)
