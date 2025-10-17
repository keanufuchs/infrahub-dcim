import os
from pathlib import Path
from time import sleep

import httpx
from invoke.context import Context
from invoke.tasks import task

# If no version is indicated, we will take the latest
VERSION = os.getenv("INFRAHUB_IMAGE_VER", None)
CURRENT_DIRECTORY = Path(__file__).resolve()
MAIN_DIRECTORY_PATH = Path(__file__).parent


@task(help={"cache": "Use cache when building (default: True)"})
def build(ctx: Context, cache: bool = True) -> None:
    """
    Build the custom Docker images defined in docker-compose.override.yml.
    """
    download_compose_file(ctx, override=False)
    compose_cmd = "docker compose -f docker-compose.yml -f docker-compose.override.yml build"
    if not cache:
        compose_cmd += " --no-cache"
    with ctx.cd(MAIN_DIRECTORY_PATH):
        ctx.run(compose_cmd, pty=True)


@task(help={"build": "Build images before starting (default: False)"})
def start(ctx: Context, build: bool = False) -> None:
    """
    Start the services using docker-compose in detached mode.
    """
    download_compose_file(ctx, override=False)
    compose_cmd = "docker compose -f docker-compose.yml -f docker-compose.override.yml up -d"
    if build:
        compose_cmd += " --build"
    ctx.run(compose_cmd, pty=True)


@task
def destroy(ctx: Context) -> None:
    """
    Stop and remove containers, networks, and volumes.
    """
    download_compose_file(ctx, override=False)
    ctx.run("docker compose -f docker-compose.yml -f docker-compose.override.yml down -v", pty=True)


@task
def load(ctx: Context) -> None:
    load_schema(ctx)
    load_menu(ctx)
    load_object(ctx)
    # sleep(5)
    # # Load base objects first
    # ctx.run("infrahubctl object load objects/00-Mix", pty=True)
    # ctx.run("infrahubctl object load objects/01-Organization", pty=True)
    # ctx.run("infrahubctl object load objects/02-Location", pty=True)
    # ctx.run("infrahubctl object load objects/03-Dcim", pty=True)
    # # Load ACI objects in stages to handle parent-child dependencies
    # print("Loading ACI VRFs and VPC Domains...")
    # ctx.run("infrahubctl object load objects/04-ACI/01-VRFs.yml", pty=True)
    # ctx.run("infrahubctl object load objects/04-ACI/02-VpcDomains.yml", pty=True)
    # print("Waiting for VRFs and relationships to be fully committed (15 seconds)...")
    # sleep(15)  # Wait for VRFs to be committed and relationships initialized
    # print("Loading ACI Bridge Domains...")
    # ctx.run("infrahubctl object load objects/04-ACI/03-BridgeDomains.yml", pty=True)
    # print("Waiting for Bridge Domains and relationships to be fully committed (15 seconds)...")
    # sleep(15)  # Wait for Bridge Domains to be committed and relationships initialized
    # print("Loading ACI Endpoint Groups...")
    # ctx.run("infrahubctl object load objects/04-ACI/04-EndpointGroups.yml", pty=True)
    # print("Waiting for EPGs and relationships to be fully committed (10 seconds)...")
    # sleep(10)  # Wait for EPGs to be committed and relationships initialized
    # print("Loading ACI VPC Interfaces...")
    # ctx.run("infrahubctl object load objects/04-ACI/05-VpcInterfaces.yml", pty=True)
    # ctx.run("infrahubctl object load repository.yml", pty=True)


@task
def stop(ctx: Context) -> None:
    """
    Stop containers and remove networks.
    """
    download_compose_file(ctx, override=False)
    ctx.run("docker compose -f docker-compose.yml -f docker-compose.override.yml down", pty=True)


@task(help={"component": "Optional name of a specific service to restart."})
def restart(ctx: Context, component: str = "") -> None:
    """
    Restart all services or a specific one using docker-compose.
    """
    download_compose_file(ctx, override=False)
    if component:
        ctx.run(f"docker compose -f docker-compose.yml -f docker-compose.override.yml restart {component}", pty=True)
        return

    ctx.run("docker compose -f docker-compose.yml -f docker-compose.override.yml restart", pty=True)


@task
def load_schema(ctx: Context) -> None:
    """
    Load schemas into InfraHub using infrahubctl.
    """
    ctx.run("infrahubctl schema load schemas", pty=True)


@task
def load_menu(ctx: Context) -> None:
    """
    Load schemas into InfraHub using infrahubctl.
    """
    ctx.run("infrahubctl menu load menus", pty=True)


@task
def load_object(ctx: Context) -> None:
    """
    Load objects into InfraHub using infrahubctl.
    """
    ctx.run("infrahubctl object load objects", pty=True)


@task
def test(ctx: Context) -> None:
    """
    Run tests using pytest.
    """
    ctx.run("pytest tests", pty=True)


@task(help={"override": "Redownload the compose file even if it already exists."})
def download_compose_file(ctx: Context, override: bool = False) -> Path:  # noqa: ARG001
    """
    Download docker-compose.yml from InfraHub if missing or override is True.
    """
    compose_file = Path("./docker-compose.yml")

    if compose_file.exists() and not override:
        return compose_file

    response = httpx.get("https://infrahub.opsmill.io")
    response.raise_for_status()

    with compose_file.open("w", encoding="utf-8") as f:
        f.write(response.content.decode())

    return compose_file


@task(name="format")
def format_python(ctx: Context) -> None:
    """Run RUFF to format all Python files."""

    exec_cmds = ["ruff format .", "ruff check . --fix"]
    with ctx.cd(MAIN_DIRECTORY_PATH):
        for cmd in exec_cmds:
            ctx.run(cmd, pty=True)


@task
def lint_yaml(ctx: Context) -> None:
    """Run Linter to check all Python files."""
    print(" - Check code with yamllint")
    exec_cmd = "yamllint ."
    with ctx.cd(MAIN_DIRECTORY_PATH):
        ctx.run(exec_cmd, pty=True)


@task
def lint_mypy(ctx: Context) -> None:
    """Run Linter to check all Python files."""
    print(" - Check code with mypy")
    exec_cmd = "mypy --show-error-codes infrahub_sdk"
    with ctx.cd(MAIN_DIRECTORY_PATH):
        ctx.run(exec_cmd, pty=True)


@task
def lint_ruff(ctx: Context) -> None:
    """Run Linter to check all Python files."""
    print(" - Check code with ruff")
    exec_cmd = "ruff check ."
    with ctx.cd(MAIN_DIRECTORY_PATH):
        ctx.run(exec_cmd, pty=True)


@task(name="lint")
def lint_all(ctx: Context) -> None:
    """Run all linters."""
    lint_yaml(ctx)
    lint_ruff(ctx)
    lint_mypy(ctx)
