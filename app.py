from __future__ import annotations

import math
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

import pandas as pd
import requests
import streamlit as st


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="RentWise AI",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# DEPLOYMENT CONFIG
# ============================================================

def get_api_base_url() -> str:
    """
    Local:
        http://127.0.0.1:8000

    Streamlit Cloud:
        set API_BASE_URL in Streamlit Secrets
    """

    # Environment variable
    env_url = os.getenv(
        "API_BASE_URL",
        "",
    ).strip()

    if env_url:
        return env_url.rstrip("/")

    # Streamlit Secrets
    try:
        secret_url = st.secrets.get(
            "API_BASE_URL",
            "",
        )

        if secret_url:
            return str(
                secret_url
            ).strip().rstrip("/")

    except Exception:
        pass

    # Local development fallback
    return "http://127.0.0.1:8000"


API_BASE = get_api_base_url()


# ============================================================
# FASTAPI HEALTH CHECK
# ============================================================

@st.cache_data(
    ttl=10,
    show_spinner=False,
)
def check_backend() -> bool:

    try:

        response = requests.get(
            f"{API_BASE}/health",
            timeout=10,
        )

        return response.status_code == 200

    except requests.RequestException:

        return False


fastapi_ok = check_backend()


# ============================================================
# API GET
# ============================================================

def api_get(
    endpoint: str,
    params: dict[str, Any] | None = None,
    timeout: int = 30,
):

    try:

        response = requests.get(
            f"{API_BASE}{endpoint}",
            params=params,
            timeout=timeout,
        )

        response.raise_for_status()

        return response.json()

    except requests.exceptions.ConnectionError:

        st.error(
            "FastAPI backend is not reachable."
        )

        return None

    except requests.exceptions.Timeout:

        st.error(
            f"API request timed out: {endpoint}"
        )

        return None

    except requests.exceptions.HTTPError:

        try:
            detail = response.json()
        except Exception:
            detail = response.text

        st.error(
            f"API error:\n{detail}"
        )

        return None

    except Exception as exc:

        st.error(
            f"Unexpected API error:\n{exc}"
        )

        return None


# ============================================================
# API POST
# ============================================================

def api_post(
    endpoint: str,
    payload: Any,
    timeout: int = 60,
):

    try:

        response = requests.post(
            f"{API_BASE}{endpoint}",
            json=payload,
            timeout=timeout,
        )

        response.raise_for_status()

        return response.json()

    except requests.exceptions.ConnectionError:

        st.error(
            "FastAPI backend is not reachable."
        )

        return None

    except requests.exceptions.Timeout:

        st.error(
            f"API request timed out: {endpoint}"
        )

        return None

    except requests.exceptions.HTTPError:

        try:
            detail = response.json()
        except Exception:
            detail = response.text

        st.error(
            f"API error:\n{detail}"
        )

        return None

    except Exception as exc:

        st.error(
            f"Unexpected API error:\n{exc}"
        )

        return None


# ============================================================
# API PUT
# ============================================================

def api_put(
    endpoint: str,
    payload: Any,
    timeout: int = 30,
):

    try:

        response = requests.put(
            f"{API_BASE}{endpoint}",
            json=payload,
            timeout=timeout,
        )

        response.raise_for_status()

        return response.json()

    except requests.exceptions.RequestException as exc:

        st.error(
            f"API error:\n{exc}"
        )

        return None


# ============================================================
# API DELETE
# ============================================================

def api_delete(
    endpoint: str,
    timeout: int = 30,
):

    try:

        response = requests.delete(
            f"{API_BASE}{endpoint}",
            timeout=timeout,
        )

        response.raise_for_status()

        return response.json()

    except requests.exceptions.RequestException as exc:

        st.error(
            f"API error:\n{exc}"
        )

        return None


# ============================================================
# HELPERS
# ============================================================

def money(value: Any) -> str:

    try:
        return f"₹{float(value):,.0f}"
    except (TypeError, ValueError):
        return "₹0"


def number(
    value: Any,
    default: float = 0.0,
) -> float:

    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def city_from_location(
    location: Any,
) -> str:
    """
    Extract city from:
        'Salt Lake, Kolkata'
        'Pune'
        'Kolkata, West Bengal'
    """

    if not location:
        return "Unknown"

    parts = [
        item.strip()
        for item in str(location).split(",")
        if item.strip()
    ]

    if not parts:
        return "Unknown"

    # In our normalized rental data,
    # city is normally the last part.
    return parts[-1]


def normalize_properties(
    data: Any,
) -> list[dict[str, Any]]:

    if isinstance(data, list):
        return data

    if isinstance(data, dict):

        for key in [
            "properties",
            "results",
            "items",
        ]:

            if isinstance(
                data.get(key),
                list,
            ):
                return data[key]

    return []


# ============================================================
# CACHED PROPERTY LOAD
# ============================================================

@st.cache_data(
    ttl=60,
    show_spinner=False,
)
def load_properties(
    limit: int = 150,
    offset: int = 0,
    city: str | None = None,
):

    params = {
        "limit": limit,
        "offset": offset,
    }

    if city:
        params["city"] = city

    data = api_get(
        "/properties",
        params=params,
        timeout=30,
    )

    return normalize_properties(
        data
    )


# ============================================================
# RENTAL CITY LIST
# ============================================================

@st.cache_data(
    ttl=60,
    show_spinner=False,
)
def load_city_list():

    response = api_get(
        "/properties/cities",
        timeout=30,
    )

    if isinstance(
        response,
        dict,
    ):

        return sorted(
            response.get(
                "cities",
                [],
            )
        )

    return []


# ============================================================
# CITY-SPECIFIC PROPERTY LOADER
# ============================================================

@st.cache_data(
    ttl=30,
    show_spinner=False,
)
def load_city_properties(
    city: str,
    limit: int = 1000,
):

    if not city:
        return []

    response = api_get(
        "/properties",
        params={
            "city": city,
            "limit": int(limit),
            "offset": 0,
        },
        timeout=30,
    )

    return normalize_properties(response)


def city_property_selector(
    section_key: str,
):
    """
    Search/select a city first, then fetch properties
    from that city. This avoids the old first-150 limitation.
    """

    cities = load_city_list()

    if not cities:

        st.warning(
            "No rental cities are available."
        )

        return None, []

    search_text = st.text_input(
        "🔎 Search City",
        placeholder="Durgapur, Asansol, Kolkata...",
        key=f"{section_key}_city_search",
    )

    if search_text.strip():

        filtered_cities = [
            city
            for city in cities
            if search_text.strip().lower() in city.lower()
        ]

    else:

        filtered_cities = cities

    if not filtered_cities:

        st.warning(
            "No matching rental city found."
        )

        return None, []

    selected_city = st.selectbox(
        "📍 Select City",
        filtered_cities,
        key=f"{section_key}_city",
    )

    city_properties = load_city_properties(
        selected_city,
        limit=1000,
    )

    if not city_properties:

        st.info(
            f"No rental properties found in {selected_city}."
        )

        return selected_city, []

    return selected_city, city_properties


# ============================================================
# LOCATION MASTER SEARCH
# ============================================================

@st.cache_data(
    ttl=60,
    show_spinner=False,
)
def search_locations(
    query: str,
):

    if not query.strip():
        return []

    response = api_get(
        "/locations/search",
        params={
            "query": query,
            "limit": 20,
        },
        timeout=30,
    )

    if isinstance(
        response,
        dict,
    ):

        return response.get(
            "results",
            [],
        )

    return []


# ============================================================
# MARKET ANALYTICS
# ============================================================

@st.cache_data(
    ttl=300,
    show_spinner=False,
)
def load_market_analytics(
    city: str | None = None,
):

    params = {}

    if city:
        params["city"] = city

    return api_get(
        "/market-analytics",
        params=params or None,
        timeout=60,
    )


# ============================================================
# INITIAL DATA
# ============================================================

if fastapi_ok:

    properties = load_properties(
        limit=150
    )

    rental_cities = load_city_list()

else:

    properties = []

    rental_cities = []


# ============================================================
# SIDEBAR
# ============================================================

st.sidebar.title(
    "🏠 RentWise AI"
)

st.sidebar.caption(
    "Intelligent Rental Property Decision Assistant"
)

st.sidebar.divider()


# ============================================================
# LOCATION SEARCH
# ============================================================

st.sidebar.subheader(
    "📍 "
)

location_query = st.sidebar.text_input(
    "Search city / district / pincode",
    placeholder="Kolkata, Durgapur, Pune...",
)

if location_query.strip():

    location_results = search_locations(
        location_query
    )

    if location_results:

        st.sidebar.success(
            f"{len(location_results)} location matches"
        )

        for item in location_results[:10]:

            city = item.get(
                "city",
                "",
            )

            district = item.get(
                "district",
                "",
            )

            state = item.get(
                "state",
                "",
            )

            pincode = item.get(
                "pincode",
                "",
            )

            source = item.get(
                "source",
                "",
            )

            parts = [
                value
                for value in [
                    city,
                    district,
                    state,
                    pincode,
                ]
                if value
            ]

            st.sidebar.write(
                " • ".join(parts)
            )

            if source == "rental_database":

                st.sidebar.caption(
                    "Rental data available"
                )

            elif source == "location_master":

                st.sidebar.caption(
                    "Location master"
                )

    else:

        st.sidebar.info(
            "No matching location found."
        )

# ============================================================
# NAVIGATION
# ============================================================

menu = st.sidebar.radio(
    "Navigation",
    [
        "🏆 Personalized Recommendation",
        "⚖️ Compare Properties",
        "🧮 Affordability Analysis",
        "🚆 Commute Calculator",
        "🚨 Deal Anomaly",
        "📝 Viewing Checklist",
        "🔖 Favorites",
        "📈 Market Analytics",
        "🏠 Property Details",
        "📍 Map View",
        "➕ Add Property",
        "🤖 ML Model",
    ],
)


# ============================================================
# PAGE HEADER
# ============================================================

st.title(
    "🏠 RentWise AI"
)

st.caption(
    "AI-powered rental decision intelligence"
)


# ============================================================
# 1. PERSONALIZED RECOMMENDATION
# ============================================================

if menu == "🏆 Personalized Recommendation":

    st.header(
        "🏆 Personalized Property Recommendation"
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        budget = st.number_input(
            "Maximum Monthly Budget (₹)",
            min_value=0.0,
            value=15000.0,
            step=500.0,
        )

    with col2:

        bedrooms = st.number_input(
            "Minimum Bedrooms",
            min_value=1,
            max_value=10,
            value=2,
        )

    with col3:

        max_distance = st.number_input(
            "Maximum Distance (km)",
            min_value=0.0,
            value=10.0,
            step=0.5,
        )

    location_options = [
        "Any Location"
    ] + rental_cities

    selected_location = st.selectbox(
        "Preferred Rental City",
        location_options,
    )

    preferred_location = (
        None
        if selected_location == "Any Location"
        else selected_location
    )

    furnished_required = st.checkbox(
        "Furnished required"
    )

    st.caption(
        "Rental city dropdown mein wahi cities "
        "shown hain jinke actual rental records hain. "
        "Other Indian locations ke liye sidebar search use karo."
    )

    if st.button(
        "🤖 Find My Best Properties",
        type="primary",
        use_container_width=True,
    ):

        payload = {
            "budget": budget,
            "bedrooms": bedrooms,
            "preferred_location": preferred_location,
            "max_distance_km": max_distance,
            "furnished_required": furnished_required,
        }

        with st.spinner(
            "Analyzing rental properties..."
        ):

            response = api_post(
                "/recommendations/rank",
                payload,
                timeout=300,
            )

        if response:

            results = response.get(
                "results",
                [],
            )

            if not results:

                st.warning(
                    "No matching properties found."
                )

            else:

                top = results[0]

                st.subheader(
                    "🏆 Best Match"
                )

                a, b, c, d = st.columns(4)

                a.metric(
                    "Rent",
                    money(
                        top.get("rent")
                    ),
                )

                b.metric(
                    "True Monthly Cost",
                    money(
                        top.get(
                            "true_monthly_cost"
                        )
                    ),
                )

                c.metric(
                    "RentWise Score",
                    f"{number(top.get('score')):.1f}/100",
                )

                d.metric(
                    "Fair Rent",
                    money(
                        top.get(
                            "predicted_fair_rent"
                        )
                    ),
                )

                st.info(
                    f"""
**{top.get('title', 'Property')}**

📍 {top.get('location', 'Unknown')}

🏆 Recommendation:
{top.get('recommendation', 'N/A')}

🚨 Deal Status:
{top.get('deal_status', 'N/A')}
"""
                )

                df = pd.DataFrame(
                    results
                )

                columns = [
                    column
                    for column in [
                        "title",
                        "location",
                        "rent",
                        "true_monthly_cost",
                        "predicted_fair_rent",
                        "difference_percent",
                        "score",
                        "deal_status",
                        "recommendation",
                        "bedrooms",
                    ]
                    if column in df.columns
                ]

                st.dataframe(
                    df[columns],
                    use_container_width=True,
                    hide_index=True,
                )



# ============================================================
# 2. COMPARE PROPERTIES
# ============================================================

elif menu == "⚖️ Compare Properties":

    st.header(
        "⚖️ Compare Properties"
    )

    selected_city, city_properties = (
        city_property_selector(
            "compare",
            "📍 Select City",
        )
    )

    if not city_properties:

        st.stop()

    # --------------------------------------------------------
    # PROPERTY OPTIONS
    # --------------------------------------------------------

    property_options = {
        (
            f"{prop.get('title', 'Property')} "
            f"(ID {prop.get('id')})"
        ):
        prop.get("id")

        for prop in city_properties
        if isinstance(prop, dict)
    }

    if not property_options:

        st.warning(
            f"No properties available in {selected_city}."
        )

    else:

        selected = st.multiselect(
            (
                f"Select 2–4 properties "
                f"from {selected_city}"
            ),
            list(
                property_options.keys()
            ),
            max_selections=4,
            key="compare_properties",
        )

        selected_ids = [
            property_options[item]
            for item in selected
        ]

        st.caption(
            f"✅ {len(city_properties)} properties "
            f"available in {selected_city}"
        )

        # ----------------------------------------------------
        # COMPARE
        # ----------------------------------------------------

        if st.button(
            "⚖️ Compare Selected Properties",
            type="primary",
            use_container_width=True,
        ):

            if len(selected_ids) < 2:

                st.warning(
                    "Please select at least 2 properties."
                )

            else:

                response = api_post(
                    "/compare",
                    selected_ids,
                    timeout=30,
                )

                if response:

                    comparison_properties = (
                        response.get(
                            "properties",
                            [],
                        )
                    )

                    df = pd.DataFrame(
                        comparison_properties
                    )

                    if df.empty:

                        st.warning(
                            "No comparison data returned."
                        )

                    else:

                        # ------------------------------------------------
                        # SUMMARY TABLE
                        # ------------------------------------------------

                        columns = [
                            column
                            for column in [
                                "title",
                                "location",
                                "rent",
                                "maintenance",
                                "transport_cost",
                                "true_monthly_cost",
                                "yearly_cost",
                                "price_per_sqft",
                                "bedrooms",
                                "bathrooms",
                                "area_sqft",
                                "distance_km",
                                "deposit",
                                "furnished",
                            ]
                            if column in df.columns
                        ]

                        st.dataframe(
                            df[columns],
                            use_container_width=True,
                            hide_index=True,
                        )

                        # ------------------------------------------------
                        # BEST VALUE
                        # ------------------------------------------------

                        if (
                            "true_monthly_cost"
                            in df.columns
                        ):

                            cheapest_index = (
                                df[
                                    "true_monthly_cost"
                                ]
                                .astype(float)
                                .idxmin()
                            )

                            cheapest = df.loc[
                                cheapest_index
                            ]

                            st.success(
                                (
                                    "💰 Lowest true monthly "
                                    "cost: "
                                    f"{cheapest.get('title', 'Property')} "
                                    f"— "
                                    f"{money(cheapest.get('true_monthly_cost'))}"
                                )
                            )
# ============================================================
# 3. AFFORDABILITY
# ============================================================

elif menu == "🧮 Affordability Analysis":

    st.header(
        "🧮 Affordability Analysis"
    )

    selected_city, city_properties = city_property_selector(
        "affordability"
    )

    if not city_properties:
        st.stop()

    property_options = {
        (
            f"{prop.get('title', 'Property')} "
            f"(ID {prop.get('id')})"
        ):
            prop.get("id")

        for prop in city_properties
        if isinstance(prop, dict)
    }

    if not property_options:
        st.warning(
            f"No properties available in {selected_city}."
        )
        st.stop()

    selected = st.selectbox(
        f"🏠 Select Property in {selected_city}",
        list(property_options.keys()),
        key="affordability_property",
    )

    income = st.number_input(
        "Monthly Income (₹)",
        min_value=0.0,
        value=40000.0,
        step=1000.0,
        key="affordability_income",
    )

    if st.button(
        "🧮 Analyze Affordability",
        type="primary",
        use_container_width=True,
    ):

        response = api_get(
            f"/analysis/affordability/{property_options[selected]}",
            params={"income": float(income)},
            timeout=30,
        )

        if response:

            st.subheader(
                "💰 Affordability Result"
            )

            a, b, c, d = st.columns(4)

            a.metric(
                "True Monthly Cost",
                money(
                    response.get(
                        "true_monthly_cost"
                    )
                ),
            )

            b.metric(
                "Yearly Cost",
                money(
                    response.get(
                        "yearly_cost"
                    )
                ),
            )

            c.metric(
                "Housing Ratio",
                f"{number(response.get('ratio_percent')):.1f}%",
            )

            d.metric(
                "Status",
                response.get(
                    "status",
                    "UNKNOWN",
                ),
            )

            ratio = number(
                response.get(
                    "ratio_percent"
                )
            )

            if ratio <= 30:

                st.success(
                    "✅ This property is within a generally comfortable housing-cost range."
                )

            elif ratio <= 40:

                st.warning(
                    "⚠️ This property may take a significant portion of monthly income."
                )

            else:

                st.error(
                    "🚨 This property may be expensive relative to the entered income."
                )



# ============================================================
# 4. COMMUTE
# ============================================================

elif menu == "🚆 Commute Calculator":

    st.header(
        "🚆 Commute Cost Calculator"
    )

    st.info(
        "Commute depends on your actual "
        "workplace/college destination."
    )

    distance = st.number_input(
        "One-way distance (km)",
        min_value=0.0,
        value=5.0,
        step=0.5,
    )

    daily_cost = st.number_input(
        "Daily Transport Cost (₹)",
        min_value=0.0,
        value=80.0,
        step=10.0,
    )

    days = st.number_input(
        "Commute Days / Month",
        min_value=1,
        max_value=31,
        value=26,
    )

    if st.button(
        "🚆 Calculate Commute",
        type="primary",
        use_container_width=True,
    ):

        monthly = (
            daily_cost
            * days
        )

        yearly = (
            monthly
            * 12
        )

        distance_total = (
            distance
            * 2
            * days
        )

        a, b, c = st.columns(3)

        a.metric(
            "Monthly Cost",
            money(monthly),
        )

        b.metric(
            "Yearly Cost",
            money(yearly),
        )

        c.metric(
            "Monthly Distance",
            f"{distance_total:,.0f} km",
        )


# ============================================================
# 5. DEAL ANOMALY
# ============================================================

elif menu == "🚨 Deal Anomaly":

    st.header(
        "🚨 Rental Deal Anomaly Detector"
    )

    st.write(
        "Detect potentially overpriced, "
        "underpriced and unusual listings."
    )

    if st.button(
        "🚨 Analyze Rental Market",
        type="primary",
        use_container_width=True,
    ):

        with st.spinner(
            "Running ML anomaly detection..."
        ):

            response = api_get(
                "/anomaly-analysis",
                timeout=300,
            )

        if response:

            rows = response.get(
                "results",
                [],
            )

            if not rows:

                st.warning(
                    response.get(
                        "message",
                        "No anomaly data available.",
                    )
                )

            else:

                df = pd.DataFrame(
                    rows
                )

                if "status" not in df.columns:

                    df["status"] = "UNKNOWN"

                normalized_status = (
                    df["status"]
                    .astype(str)
                    .str.upper()
                    .str.strip()
                )

                flagged = df[
                    normalized_status
                    != "WITHIN EXPECTED RANGE"
                ]

                good_deals = int(
                    (
                        normalized_status
                        == "POTENTIAL GOOD DEAL"
                    ).sum()
                )

                a, b, c = st.columns(3)

                a.metric(
                    "Analyzed",
                    len(df),
                )

                b.metric(
                    "Flagged",
                    len(flagged),
                )

                c.metric(
                    "Potential Good Deals",
                    good_deals,
                )

                columns = [
                    column
                    for column in [
                        "title",
                        "location",
                        "rent",
                        "predicted_fair_rent",
                        "difference_percent",
                        "status",
                        "anomaly_flag",
                    ]
                    if column in df.columns
                ]

                st.dataframe(
                    df[columns],
                    use_container_width=True,
                    hide_index=True,
                )

                st.subheader(
                    "🚨 Flagged Properties"
                )

                if flagged.empty:

                    st.success(
                        "No properties are currently flagged."
                    )

                else:

                    st.dataframe(
                        flagged[columns],
                        use_container_width=True,
                        hide_index=True,
                    )


# ============================================================
# 6. VIEWING CHECKLIST
# ============================================================

elif menu == "📝 Viewing Checklist":

    st.header(
        "📝 Property Viewing Checklist"
    )

    selected_city, city_properties = city_property_selector(
        "checklist"
    )

    if not city_properties:
        st.stop()

    property_options = {
        (
            f"{prop.get('title', 'Property')} "
            f"(ID {prop.get('id')})"
        ):
            prop.get("id")

        for prop in city_properties
        if isinstance(prop, dict)
    }

    if not property_options:
        st.warning(
            f"No properties available in {selected_city}."
        )
        st.stop()

    selected = st.selectbox(
        f"🏠 Select Property in {selected_city}",
        list(property_options.keys()),
        key="checklist_property",
    )

    property_id = property_options[selected]

    current = api_get(
        f"/checklist/{property_id}",
        timeout=30,
    )

    if not isinstance(current, dict):
        current = {}

    water = st.checkbox(
        "Water supply checked",
        value=bool(
            current.get(
                "water_supply",
                False,
            )
        ),
    )

    electricity = st.checkbox(
        "Electricity meter checked",
        value=bool(
            current.get(
                "electricity_meter",
                False,
            )
        ),
    )

    mobile = st.checkbox(
        "Mobile network checked",
        value=bool(
            current.get(
                "mobile_network",
                False,
            )
        ),
    )

    leakage = st.checkbox(
        "Leakage checked",
        value=bool(
            current.get(
                "leakage_checked",
                False,
            )
        ),
    )

    parking = st.checkbox(
        "Parking checked",
        value=bool(
            current.get(
                "parking_checked",
                False,
            )
        ),
    )

    security = st.checkbox(
        "Security checked",
        value=bool(
            current.get(
                "security_checked",
                False,
            )
        ),
    )

    landlord = st.checkbox(
        "Landlord verified",
        value=bool(
            current.get(
                "landlord_verified",
                False,
            )
        ),
    )

    notes = st.text_area(
        "Viewing Notes",
        value=current.get(
            "notes",
            "",
        ),
    )

    if st.button(
        "💾 Save Checklist",
        type="primary",
        use_container_width=True,
    ):

        response = api_put(
            f"/checklist/{property_id}",
            {
                "water_supply": bool(water),
                "electricity_meter": bool(electricity),
                "mobile_network": bool(mobile),
                "leakage_checked": bool(leakage),
                "parking_checked": bool(parking),
                "security_checked": bool(security),
                "landlord_verified": bool(landlord),
                "notes": notes,
            },
            timeout=30,
        )

        if response:

            st.success(
                "✅ Checklist saved."
            )



# ============================================================
# 7. FAVORITES
# ============================================================

elif menu == "🔖 Favorites":

    st.header(
        "🔖 Favorite Properties"
    )

    response = api_get(
        "/favorites"
    )

    favorites = normalize_properties(
        response
    )

    if not favorites:

        st.info(
            "No favorites yet."
        )

    else:

        for prop in favorites:

            with st.container(
                border=True
            ):

                a, b, c = st.columns(
                    [4, 2, 1]
                )

                a.markdown(
                    f"### {prop.get('title', 'Property')}"
                )

                a.caption(
                    prop.get(
                        "location",
                        "Unknown",
                    )
                )

                b.metric(
                    "Rent",
                    money(
                        prop.get(
                            "rent"
                        )
                    ),
                )

                if c.button(
                    "Remove",
                    key=(
                        f"remove_"
                        f"{prop.get('id')}"
                    ),
                ):

                    api_delete(
                        f"/favorites/"
                        f"{prop.get('id')}"
                    )

                    st.cache_data.clear()

                    st.rerun()


# ============================================================
# 8. MARKET ANALYTICS
# ============================================================

elif menu == "📈 Market Analytics":

    st.header(
        "📈 Rental Market Analytics"
    )

    city_options = [
        "All Rental Cities"
    ] + rental_cities

    selected_city = st.selectbox(
        "Filter by Rental City",
        city_options,
    )

    city = (
        None
        if selected_city
        == "All Rental Cities"
        else selected_city
    )

    with st.spinner(
        "Loading market analytics..."
    ):

        response = load_market_analytics(
            city
        )

    if response:

        if response.get(
            "count",
            0,
        ) == 0:

            st.warning(
                response.get(
                    "message",
                    "No market data.",
                )
            )

        else:

            a, b, c, d = st.columns(4)

            a.metric(
                "Properties",
                response.get(
                    "count",
                    0,
                ),
            )

            b.metric(
                "Average Rent",
                money(
                    response.get(
                        "average_rent"
                    )
                ),
            )

            c.metric(
                "Median Rent",
                money(
                    response.get(
                        "median_rent"
                    )
                ),
            )

            d.metric(
                "Average ₹/sqft",
                (
                    "₹"
                    + f"{number(response.get('average_price_per_sqft')):.2f}"
                ),
            )

            by_location = response.get(
                "by_location",
                {},
            )

            if by_location:

                st.subheader(
                    "Average Rent by Location"
                )

                location_df = pd.DataFrame(
                    list(
                        by_location.items()
                    ),
                    columns=[
                        "Location",
                        "Average Rent",
                    ],
                )

                st.bar_chart(
                    location_df.set_index(
                        "Location"
                    )
                )

            by_bedrooms = response.get(
                "by_bedrooms",
                {},
            )

            if by_bedrooms:

                st.subheader(
                    "Average Rent by Bedrooms"
                )

                bedroom_df = pd.DataFrame(
                    list(
                        by_bedrooms.items()
                    ),
                    columns=[
                        "Bedrooms",
                        "Average Rent",
                    ],
                )

                st.bar_chart(
                    bedroom_df.set_index(
                        "Bedrooms"
                    )
                )


# ============================================================
# 9. PROPERTY DETAILS
# ============================================================

elif menu == "🏠 Property Details":

    st.header(
        "🏠 Property Detail Analyzer"
    )

    selected_city, city_properties = city_property_selector(
        "property_details"
    )

    if not city_properties:
        st.stop()

    property_options = {
        (
            f"{prop.get('title', 'Property')} "
            f"(ID {prop.get('id')})"
        ):
            prop

        for prop in city_properties
        if isinstance(prop, dict)
    }

    if not property_options:
        st.warning(
            f"No properties available in {selected_city}."
        )
        st.stop()

    selected = st.selectbox(
        f"🏠 Properties in {selected_city}",
        list(property_options.keys()),
        key="details_property",
    )

    prop = property_options[selected]

    st.subheader(
        prop.get(
            "title",
            "Property",
        )
    )

    st.caption(
        prop.get(
            "location",
            "Unknown",
        )
    )

    a, b, c, d = st.columns(4)

    a.metric(
        "Rent",
        money(
            prop.get("rent")
        ),
    )

    b.metric(
        "Area",
        f"{number(prop.get('area_sqft')):,.0f} sqft",
    )

    c.metric(
        "Bedrooms",
        prop.get(
            "bedrooms",
            "N/A",
        ),
    )

    d.metric(
        "Bathrooms",
        prop.get(
            "bathrooms",
            "N/A",
        ),
    )

    city_value = prop.get("city")

    if not city_value:
        city_value = city_from_location(
            prop.get("location")
        )

    st.write(
        f"**City:** {city_value}"
    )

    st.write(
        f"**District:** "
        f"{prop.get('district') or 'Not available'}"
    )

    st.write(
        f"**State:** "
        f"{prop.get('state') or 'Not available'}"
    )

    st.write(
        f"**Pincode:** "
        f"{prop.get('pincode') or 'Not available'}"
    )

    st.write(
        f"**Property Type:** "
        f"{prop.get('property_type', 'N/A')}"
    )

    st.write(
        "**Furnished:** "
        + (
            "Yes"
            if prop.get(
                "furnished",
                False,
            )
            else "No"
        )
    )

    area = number(
        prop.get(
            "area_sqft"
        )
    )

    rent = number(
        prop.get(
            "rent"
        )
    )

    price_sqft = (
        rent / area
        if area > 0
        else 0
    )

    st.metric(
        "Price / sqft",
        f"₹{price_sqft:.2f}",
    )

    st.write(
        f"**Maintenance:** {money(prop.get('maintenance'))}"
    )

    st.write(
        f"**Deposit:** {money(prop.get('deposit'))}"
    )

    st.write(
        f"**Transport Cost:** {money(prop.get('transport_cost'))}"
    )

    st.write(
        "**Amenities:**",
        prop.get(
            "amenities",
            "Not provided",
        ),
    )

    property_id = prop.get("id")

    if st.button(
        "🔖 Add to Favorites",
        key=f"favorite_details_{property_id}",
    ):

        response = api_post(
            f"/favorites/{property_id}",
            {},
            timeout=30,
        )

        if response:

            st.success(
                "✅ Added to favorites."
            )



# ============================================================
# 10. MAP
# ============================================================

elif menu == "📍 Map View":

    st.header(
        "📍 Rental Property Map"
    )

    city_options = [
        "All Rental Cities"
    ] + rental_cities

    selected_city = st.selectbox(
        "Filter by City",
        city_options,
    )

    selected_city_value = (
        None
        if selected_city
        == "All Rental Cities"
        else selected_city
    )

    map_properties = load_properties(
        limit=500,
        city=selected_city_value,
    )

    rows = []

    for prop in map_properties:

        lat = prop.get(
            "latitude"
        )

        lon = prop.get(
            "longitude"
        )

        if lat is None or lon is None:
            continue

        try:

            lat = float(lat)
            lon = float(lon)

            if math.isnan(lat):
                continue

            if math.isnan(lon):
                continue

        except Exception:

            continue

        rows.append(
            {
                "lat": lat,
                "lon": lon,
                "title": prop.get(
                    "title",
                    "Property",
                ),
            }
        )

    if not rows:

        st.info(
            "No properties with geographic "
            "coordinates are available."
        )

        st.caption(
            "The current rental datasets do not "
            "provide coordinates for every listing. "
            "RentWise does not create fake coordinates."
        )

    else:

        map_df = pd.DataFrame(
            rows
        )

        st.map(
            map_df[
                [
                    "lat",
                    "lon",
                ]
            ]
        )

        st.dataframe(
            map_df,
            use_container_width=True,
            hide_index=True,
        )


# ============================================================
# 11. ADD PROPERTY
# ============================================================

elif menu == "➕ Add Property":

    st.header(
        "➕ Add Rental Property"
    )

    with st.form(
        "add_property_form"
    ):

        col1, col2 = st.columns(2)

        with col1:

            title = st.text_input(
                "Property Title",
                placeholder="2 BHK Apartment",
            )

            location = st.text_input(
                "Location",
                placeholder="Durgapur, West Bengal",
            )

            city = st.text_input(
                "City",
                placeholder="Durgapur",
            )

            district = st.text_input(
                "District",
                placeholder="Paschim Bardhaman",
            )

            state = st.text_input(
                "State",
                placeholder="West Bengal",
            )

            pincode = st.text_input(
                "Pincode",
                placeholder="713200",
            )

            property_type = st.selectbox(
                "Property Type",
                [
                    "Apartment",
                    "House",
                    "Villa",
                    "Studio",
                    "PG",
                    "Other",
                ],
            )

            bedrooms = st.number_input(
                "Bedrooms",
                min_value=1,
                max_value=20,
                value=2,
            )

            bathrooms = st.number_input(
                "Bathrooms",
                min_value=1,
                max_value=20,
                value=2,
            )

            balconies = st.number_input(
                "Balconies",
                min_value=0,
                max_value=20,
                value=1,
            )

            area_sqft = st.number_input(
                "Area (sqft)",
                min_value=1.0,
                value=900.0,
                step=50.0,
            )

        with col2:

            rent = st.number_input(
                "Monthly Rent (₹)",
                min_value=0.0,
                value=15000.0,
                step=500.0,
            )

            maintenance = st.number_input(
                "Maintenance (₹)",
                min_value=0.0,
                value=0.0,
                step=100.0,
            )

            electricity = st.number_input(
                "Electricity (₹)",
                min_value=0.0,
                value=0.0,
                step=100.0,
            )

            internet = st.number_input(
                "Internet (₹)",
                min_value=0.0,
                value=0.0,
                step=100.0,
            )

            transport_cost = st.number_input(
                "Transport (₹)",
                min_value=0.0,
                value=0.0,
                step=100.0,
            )

            deposit = st.number_input(
                "Security Deposit (₹)",
                min_value=0.0,
                value=0.0,
                step=1000.0,
            )

            area_rate = st.number_input(
                "Area Rate (₹/sqft)",
                min_value=0.0,
                value=0.0,
                step=1.0,
            )

        furnished = st.checkbox(
            "Furnished"
        )

        amenities = st.text_input(
            "Amenities",
            placeholder="Parking, Lift, Security",
        )

        st.subheader(
            "📍 Optional Coordinates"
        )

        latitude_text = st.text_input(
            "Latitude",
            placeholder="Leave blank if unavailable",
        )

        longitude_text = st.text_input(
            "Longitude",
            placeholder="Leave blank if unavailable",
        )

        submitted = st.form_submit_button(
            "➕ Add Property",
            type="primary",
            use_container_width=True,
        )

        if submitted:

            if not title.strip():

                st.error(
                    "Property title is required."
                )

                st.stop()

            if not location.strip():

                st.error(
                    "Location is required."
                )

                st.stop()

            try:

                latitude = (
                    float(
                        latitude_text.strip()
                    )
                    if latitude_text.strip()
                    else None
                )

                longitude = (
                    float(
                        longitude_text.strip()
                    )
                    if longitude_text.strip()
                    else None
                )

            except ValueError:

                st.error(
                    "Latitude/longitude must be numeric."
                )

                st.stop()

            payload = {
                "title":
                    title.strip(),

                "location":
                    location.strip(),

                "city":
                    city.strip()
                    or None,

                "district":
                    district.strip()
                    or None,

                "state":
                    state.strip()
                    or None,

                "pincode":
                    pincode.strip()
                    or None,

                "property_type":
                    property_type,

                "bedrooms":
                    bedrooms,

                "bathrooms":
                    bathrooms,

                "balconies":
                    balconies,

                "area_sqft":
                    area_sqft,

                "rent":
                    rent,

                "maintenance":
                    maintenance,

                "electricity":
                    electricity,

                "internet":
                    internet,

                "transport_cost":
                    transport_cost,

                "deposit":
                    deposit,

                "distance_km":
                    0.0,

                "furnished":
                    furnished,

                "amenities":
                    amenities,

                "area_rate":
                    area_rate,

                "latitude":
                    latitude,

                "longitude":
                    longitude,
            }

            response = api_post(
                "/properties",
                payload,
                timeout=30,
            )

            if response:

                st.success(
                    "✅ Property added successfully."
                )

                load_properties.clear()
                load_city_list.clear()


# ============================================================
# 12. ML MODEL
# ============================================================

elif menu == "🤖 ML Model":

    st.header(
        "🤖 RentWise Machine Learning"
    )

    st.write(
        "Fair-rent prediction and anomaly detection "
        "using rental-market data."
    )

    with st.spinner(
        "Loading ML model..."
    ):

        response = api_get(
            "/ml/status",
            timeout=300,
        )

    if response:

        a, b, c, d = st.columns(4)

        a.metric(
            "Training Rows",
            response.get(
                "training_rows",
                0,
            ),
        )

        b.metric(
            "Test Rows",
            response.get(
                "test_rows",
                0,
            ),
        )

        c.metric(
            "MAE",
            money(
                response.get(
                    "mae",
                    0,
                )
            ),
        )

        d.metric(
            "R²",
            f"{number(response.get('r2')):.3f}",
        )

        st.subheader(
            "Model"
        )

        st.code(
            response.get(
                "model",
                "Unknown",
            )
        )

        st.subheader(
            "Features"
        )

        st.write(
            response.get(
                "features",
                [],
            )
        )

        st.divider()

        if st.button(
            "🔄 Retrain ML Model",
            type="primary",
            use_container_width=True,
        ):

            with st.spinner(
                "Retraining ML model..."
            ):

                trained = api_post(
                    "/ml/train",
                    {},
                    timeout=300,
                )

            if trained:

                st.success(
                    "✅ Model retrained successfully."
                )

                st.json(
                    trained
                )


# ============================================================
# FOOTER
# ============================================================

st.sidebar.divider()

st.sidebar.caption(
    "RentWise AI"
)

st.sidebar.caption(
    "FastAPI + Streamlit + SQLite + ML"
)