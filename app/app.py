"""Streamlit app to display Infrahub data for OrganizationTenant and AciEndpointGroup."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from infrahub import get_all_nodes

# Configure the page
st.set_page_config(
    page_title="Infrahub Data Viewer",
    page_icon="📊",
    layout="wide",
)

st.title("📊 Infrahub Data Viewer")
st.write("View data from OrganizationTenant and AciEndpointGroup")

# Create tabs for each data type
tab1, tab2 = st.tabs(["Organization Tenants", "ACI Endpoint Groups"])

# Tab 1: Organization Tenants
with tab1:
    st.header("Organization Tenants")

    try:
        # Fetch OrganizationTenant data
        tenants = get_all_nodes(kind="OrganizationTenant")

        if len(tenants) == 0:
            st.warning("No Organization Tenants found in Infrahub.")
        else:
            # Extract data into a list of dictionaries
            tenant_data = []
            for tenant in tenants:
                tenant_dict = {
                    "Name": tenant.name.value if hasattr(tenant, "name") else "N/A",
                    "Internal ID": tenant.internal_id.value if hasattr(tenant, "internal_id") else "N/A",
                    "Shortname": tenant.shortname.value if hasattr(tenant, "shortname") and tenant.shortname.value else "N/A",
                    "Affiliated": tenant.affiliated.value if hasattr(tenant, "affiliated") and tenant.affiliated.value is not None else "N/A",
                    "Description": tenant.description.value if hasattr(tenant, "description") and tenant.description.value else "N/A",
                }
                tenant_data.append(tenant_dict)

            # Create DataFrame and display
            df_tenants = pd.DataFrame(tenant_data)
            st.dataframe(
                df_tenants,
                use_container_width=True,
                hide_index=True,
            )

            st.success(f"Found {len(tenants)} Organization Tenant(s)")

    except Exception as e:
        st.error(f"Error fetching Organization Tenants: {str(e)}")
        st.exception(e)

# Tab 2: ACI Endpoint Groups
with tab2:
    st.header("ACI Endpoint Groups")

    try:
        # Fetch AciEndpointGroup data with related bridge_domain
        epgs = get_all_nodes(kind="AciEndpointGroup", include=["bridge_domain"])

        if len(epgs) == 0:
            st.warning("No ACI Endpoint Groups found in Infrahub.")
        else:
            # Extract data into a list of dictionaries
            epg_data = []
            for epg in epgs:
                # Get bridge domain name if available
                bridge_domain_name = "N/A"
                if hasattr(epg, "bridge_domain") and epg.bridge_domain.initialized:
                    bridge_domain_name = epg.bridge_domain.peer.display_label

                epg_dict = {
                    "Name": epg.name.value if hasattr(epg, "name") else "N/A",
                    "Computed Name": epg.computed_name.value if hasattr(epg, "computed_name") else "N/A",
                    "VLAN ID": epg.vlan_id.value if hasattr(epg, "vlan_id") else "N/A",
                    "Bridge Domain": bridge_domain_name,
                    "Description": epg.description.value if hasattr(epg, "description") and epg.description.value else "N/A",
                }
                epg_data.append(epg_dict)

            # Create DataFrame and display
            df_epgs = pd.DataFrame(epg_data)
            st.dataframe(
                df_epgs,
                use_container_width=True,
                hide_index=True,
            )

            st.success(f"Found {len(epgs)} ACI Endpoint Group(s)")

    except Exception as e:
        st.error(f"Error fetching ACI Endpoint Groups: {str(e)}")
        st.exception(e)

# Sidebar with connection info
with st.sidebar:
    st.header("Connection Info")

    # Display current Infrahub address
    if "infrahub_address" in st.session_state:
        st.info(f"Connected to: {st.session_state.infrahub_address}")
    else:
        st.info("Using default connection")

    st.markdown("---")
    st.markdown("### About")
    st.markdown(
        """
        This application displays data from Infrahub:
        - **Organization Tenants**: Customer information
        - **ACI Endpoint Groups**: Network configuration data

        Data is fetched using the Infrahub SDK.
        """
    )

    # Add refresh button
    if st.button("🔄 Refresh Data", use_container_width=True):
        st.cache_resource.clear()
        st.rerun()
