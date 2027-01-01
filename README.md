# Career Studio — public demo

A portable demonstration of a local-first Chrome assistant. The retrieval fusion and field-format modules come from the private implementation. A small standalone server and Chrome extension provide a safe demonstration with fictional facts.

## Run

Requires Python 3 with SQLite FTS5 and Chrome.

1. Run `python3 server.py` from this directory.
2. Open Chrome's extensions page, enable Developer mode, and load the `extension` folder unpacked.
3. Open a page with a labeled text field, click the extension icon, then focus the field. Choose **Read focused field** or enter a question directly.
4. Choose **Find answer**, edit the draft, and choose **Fill focused field**. Review the page before submitting anything.

The default answer uses retrieved fictional facts. To enable local drafting, start an OpenAI-compatible LM Studio server on 127.0.0.1:1234 and run `CAREER_DEMO_MODEL=your-model-id python3 server.py`. Model output needs review. The demo does not send data to external model providers.

Run tests with `python3 -m unittest test_demo`.

## Scope

This public edition is a small, portable subset. The private application also includes a richer chat, local model configuration, optional embeddings, resume generation and review, and additional field handling. Those private integrations and personal data are deliberately excluded here.

## Author

Created by Narendra Anyam. Portfolio: https://narendra101.github.io/

See [the synthetic-data walkthrough](career-studio-demo.mp4).
