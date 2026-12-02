"""SpecStream Explorer: public data lists, live web search and any page as Markdown, in one Streamlit app.

    pip install -r requirements.txt
    streamlit run streamlit_app.py
"""

import os

import pandas as pd
import streamlit as st

import specstream_client as ss

st.set_page_config(page_title="SpecStream Explorer", layout="wide")


@st.cache_data(ttl=3600, show_spinner=False)
def find_lists(words: str) -> list[dict]:
    return ss.find_lists(words)


@st.cache_data(ttl=3600, show_spinner=False)
def read_sample(page: str):
    return ss.sample(page)


def secret_key() -> str:
    try:
        return st.secrets.get("SPECSTREAM_API_KEY", "")
    except Exception:  # no secrets file
        return ""


with st.sidebar:
    st.markdown("### SpecStream Explorer")
    st.caption("The live web data engine. Data lists work with no key.")
    # The field starts empty: a default value would be sent to every visitor's browser. An empty field
    # falls back to the app's own key from Streamlit secrets or the environment, kept on the server.
    server_key = secret_key() or os.environ.get("SPECSTREAM_API_KEY", "")
    typed = st.text_input("API key", key="api_key", type="password",
                          placeholder="Optional here: this app has a key" if server_key else "Paste your key",
                          help="From Agents & API at specstream.ai/workspace. A new account gets $2 of credit, no card.")
    key = (typed or server_key).strip()
    fast = st.toggle("Fast search tier", value=True, help="On: $1 per 1,000 searches, 937 ms median. Off: $5 per 1,000.")
    st.markdown("[Get a key](https://specstream.ai/workspace) · [All lists](https://specstream.ai/data) · [Prices](https://specstream.ai/pricing)")

st.title("SpecStream Explorer")
lists_tab, search_tab, read_tab = st.tabs(["Data lists", "Web search", "Read a page"])

with lists_tab:
    words = st.text_input("Find a list", "bank failures", key="words", help="Public companies, bank failures, crowdfunding, business registrations, clinical trials, tenders and more.")
    try:
        found = find_lists(words) if words.strip() else []
    except ss.SpecStreamError as error:
        found = []
        st.error(str(error))
    if found:
        labels = {f"{item.get('title') or item['page']}  ({item.get('rows') or 0:,} rows)": item["page"] for item in found}
        choice = st.selectbox("List", list(labels))
        page = labels[choice]
        try:
            info, rows = read_sample(page)
            st.subheader(info.get("title") or page)
            price = (info.get("price_cents") or 0) / 100
            c1, c2, c3 = st.columns(3)
            c1.metric("Rows", f"{info.get('total_rows') or 0:,}")
            c2.metric("Columns", len(info.get("columns") or []))
            c3.metric("Whole list", f"${price:,.2f}")
            frame = pd.DataFrame(rows, columns=info.get("columns") or None, dtype="string")
            column_config = {"Source": st.column_config.LinkColumn("Source")} if "Source" in frame.columns else None
            st.dataframe(frame, width="stretch", hide_index=True, column_config=column_config)
            st.caption(f"The 10 newest rows, free. Every value is text, so IDs keep their leading zeros. Whole list: https://specstream.ai{page}")
            st.download_button("Download these rows as CSV", frame.to_csv(index=False).encode("utf-8"),
                               file_name=page.strip("/").replace("/", "_") + ".csv", mime="text/csv")
        except ss.SpecStreamError as error:
            st.error(str(error))
    elif words.strip():
        st.info("No list matches. Try other words, or browse https://specstream.ai/data")

with search_tab:
    with st.form("search"):
        query = st.text_input("Question or keywords", "Who won the 2026 Nobel Prize in Physics?", key="query")
        num = st.slider("Results", 1, 20, 10)
        asked = st.form_submit_button("Search the live web", key="search_go")
    if asked and query.strip():
        try:
            data = ss.search(query, key, num, fast)
            answer = data.get("answer") or {}
            if answer.get("value"):
                st.success(answer["value"])
                st.caption(f"Read from {answer.get('page') or ''}")
            for source in data.get("sources") or []:
                title = source.get("title") or source.get("url") or ""
                date = (source.get("published") or "")[:10]
                st.markdown(f"**[{title}]({source.get('url') or ''})**" + (f"  ·  {date}" if date else ""))
                if source.get("snippet"):
                    st.caption(source["snippet"])
            if not data.get("sources"):
                st.info("No results.")
        except ss.SpecStreamError as error:
            st.error(str(error))

with read_tab:
    with st.form("read"):
        url = st.text_input("Page, PDF or Office file URL", "https://www.fdic.gov/bank-failures", key="url")
        read = st.form_submit_button("Read as Markdown", key="read_go")
    if read and url.strip():
        try:
            pages = ss.extract([url.strip()], key)
            page = pages[0] if pages else {}
            if page.get("status") == "ok":
                st.subheader(page.get("title") or url)
                if page.get("published"):
                    st.caption(f"Published {page['published']}")
                st.markdown(page.get("text") or "")
                st.download_button("Download Markdown", (page.get("text") or "").encode("utf-8"), file_name="page.md")
            else:
                st.warning(f"Could not read the page: {page.get('reason') or page.get('status') or 'no text'}")
        except ss.SpecStreamError as error:
            st.error(str(error))
