"""Infrahub helper functions for Streamlit app."""

from __future__ import annotations

import os

import streamlit as st
from fast_depends import Depends, inject

from infrahub_sdk import Config, InfrahubClientSync
from infrahub_sdk.branch import BranchData  # noqa: TC001
from infrahub_sdk.client import SchemaTypeSync  # noqa: TC001


def get_instance_address() -> str:
    """Get Infrahub instance address from session state or environment."""
    if "infrahub_address" not in st.session_state or not st.session_state.infrahub_address:
        st.session_state.infrahub_address = os.environ.get("INFRAHUB_ADDRESS", "http://localhost:8000")

    if st.session_state.infrahub_address is None:
        st.exception(Exception("Can't find `INFRAHUB_ADDRESS` in variable envs..."))

    return str(st.session_state.infrahub_address)


@st.cache_resource
def get_client(branch: str = "main") -> InfrahubClientSync:
    """Get or create cached Infrahub client."""
    address: str = get_instance_address()
    return InfrahubClientSync(address=address, config=Config(default_branch=branch))


@inject
def get_all_branches(
    client: InfrahubClientSync = Depends(get_client),
) -> dict[str, BranchData]:
    """Get all branches from Infrahub."""
    return client.branch.all()


@inject(cast=False)  # type: ignore[call-overload]
def filter_nodes(
    kind: type[SchemaTypeSync] | str,
    filters: dict | None = None,
    include: list[str] | None = None,
    branch: str = "main",
    client: InfrahubClientSync = Depends(get_client),
) -> list[SchemaTypeSync]:
    """Filter nodes by kind, branch, include and filters."""
    filters = filters or {}
    return client.filters(
        kind=kind,
        branch=branch,
        include=include,
        prefetch_relationships=True,
        **filters,
    )


@inject(cast=False)  # type: ignore[call-overload]
def get_all_nodes(
    kind: type[SchemaTypeSync] | str,
    include: list[str] | None = None,
    branch: str = "main",
    client: InfrahubClientSync = Depends(get_client),
) -> list[SchemaTypeSync]:
    """Get all nodes of a specific kind."""
    return client.all(
        kind=kind,
        branch=branch,
        prefetch_relationships=True,
        include=include,
    )
