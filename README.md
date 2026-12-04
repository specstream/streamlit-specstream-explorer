# SpecStream Explorer for Streamlit: public data lists, live web search and any page as Markdown

A clean Streamlit starter app on [SpecStream](https://specstream.ai/data?src=gh-streamlit-explorer), the live web data engine. Three tabs, one small client on the Python standard library:

| Tab | What it does | Key |
|---|---|---|
| **Data lists** | find a public list by words, see its live row count and price, browse its 10 newest rows with source links, download them as CSV | no |
| **Web search** | a direct answer when the pages give one, then ranked results with date and snippet | yes |
| **Read a page** | any page, PDF or Office file as clean Markdown, ready to download | yes |

The data tab works the moment the app starts: SEC annual reporters, bank failures, Reg CF crowdfunding raises, new business registrations, clinical trials, FDA warning letters, public tenders, store locations and more. Every value is shown as text, so SEC CIKs, ZIP codes and entity numbers keep their leading zeros.

## Run

```bash
git clone https://github.com/specstream/streamlit-specstream-explorer
cd streamlit-specstream-explorer
pip install -r requirements.txt
streamlit run streamlit_app.py
```

For search and page reading, paste a key in the sidebar, or copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` with your key (Streamlit Community Cloud: the app's Secrets settings). Get a key under Agents & API at [specstream.ai/workspace](https://specstream.ai/workspace); a new account gets $2 of credit with no card, which is 2,000 fast searches.

A key set in secrets or the environment stays on the server: the sidebar field starts empty, and an empty field uses that key, so a public deployment never shows it to visitors. List searches and samples are cached for an hour.

## Build on it

`specstream_client.py` holds the calls (`find_lists`, `sample`, `search`, `extract`) and turns every API error into one plain message: a missing key, used up credit, too many calls, or a page that could not be read. Swap the tabs for your own screens and keep the client.

## Tested

`python -m unittest discover tests` runs the app headless with Streamlit's AppTest (Streamlit 1.68, Python 3.12): against a local stub of the API's reply shapes with a null answer, null titles and dates, empty cells and a page the site refused, through the no key message, a keyed search, a server key that never fills the field, and a failed read; then live on the data tab with no key (SAFE crowdfunding raises, 2,237 rows on Dec 2, 2026, with 10 digit SEC CIKs intact). `streamlit run` boots and answers its health check.

## Prices

| | Price |
|---|---|
| Free credit on sign-up | $2, which is 2,000 fast searches, no card |
| Fast search, first on WideSearch and 99 on SimpleQA Verified, 937 ms median | $1 per 1,000 |
| Default search tier | $5 per 1,000 |
| Extract API, page text as Markdown | $0.80 per 1,000 pages |
| [Monthly Pro Pass](https://specstream.ai/v1/billing/credit-plans/checkout?plan=starter) | $49 a month: 5,000 ready list rows a month and $49 of API credit |

* All lists: [specstream.ai/data](https://specstream.ai/data)
* Search API: [specstream.ai/search-api](https://specstream.ai/search-api)
* Extract API: [specstream.ai/extract-api](https://specstream.ai/extract-api)
* Prices: [specstream.ai/pricing](https://specstream.ai/pricing)

## Related data and plans

* Side by side: [SerpApi alternative](https://specstream.ai/alternatives/serpapi), [Exa alternative](https://specstream.ai/alternatives/exa), [Tavily alternative](https://specstream.ai/alternatives/tavily), [Firecrawl alternative](https://specstream.ai/alternatives/firecrawl)
* Open samples with DOIs: [SpecStream tools](https://zenodo.org/records/23904369) and [Open Web Authority 100K](https://zenodo.org/records/24798026)
* API reference, quickstarts and the MCP server: [specstream.ai/docs](https://specstream.ai/docs)
* Every request ready to run in Postman: [SpecStream API collection](https://www.postman.com/specstream-9463290/specstream/collection/b1o0cmn/specstream-api)
* Ready datasets searched in plain words: [dataset finder](https://specstream.ai/tools/dataset-finder)
* Current offers: [specstream.ai/deals](https://specstream.ai/deals)
* Monthly plans: Starter $49, Growth $199 and Scale $499, each fee paid back as API credit; Enterprise from $2,500 a month. Every new account starts with $2 of credit, no card: [specstream.ai/pricing](https://specstream.ai/pricing)

## License

MIT. The data keeps the terms of its official source.
