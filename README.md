# Observe FAQS

[Open the standalone tool](https://sfc-gh-pnguyen.github.io/observe-faqs/standalone/).
The main `standalone/index.html` contains every tool and works as a single file.

Each tool page is self-contained and can be shared directly:

- [Monitor list](https://sfc-gh-pnguyen.github.io/observe-faqs/standalone/tools/export_monitor_list.html)
- [Monitor details and recreate command](https://sfc-gh-pnguyen.github.io/observe-faqs/standalone/tools/export_monitor_details.html)
- [All monitor details](https://sfc-gh-pnguyen.github.io/observe-faqs/standalone/tools/export_all_monitor_details.html)
- [Dataset list](https://sfc-gh-pnguyen.github.io/observe-faqs/standalone/tools/export_dataset.html)
- [Import file](https://sfc-gh-pnguyen.github.io/observe-faqs/standalone/tools/import_file.html)
- [Base64 encoder](https://sfc-gh-pnguyen.github.io/observe-faqs/standalone/tools/base64_encoder.html) and [decoder](https://sfc-gh-pnguyen.github.io/observe-faqs/standalone/tools/base64_decoder.html)

The API pages make direct browser requests to Observe; your tenant must allow
the page origin through CORS. Generated monitor create commands use the
`OBSERVE_TOKEN` environment variable instead of copying your token. Set it in
your shell before running a command. `GET /v1/datasets` exports documented
metadata only; its response does not contain dataset OPAL definitions.

The dashboard Base64 tools prefer v2 definitions and accept v0 definitions as
a fallback, including Observe clipboard payloads with a `type: dashboard`
envelope and a definition in `data`. Choose **v0 only** to reject v2 input.
They preserve the entire input envelope (including dataset bindings) rather
than converting between versions. For bare v2 definitions without a `name`,
enter a dashboard name for the copied header. If you edit decoded clipboard
JSON, keep the envelope when re-encoding it.

### How to run it on your own machine

1. Install the requirements

   ```
   $ pip install -r requirements.txt
   ```

2. Run the app

   ```
   $ streamlit run streamlit_app.py
   ```
