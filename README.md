# ScamSignal

ScamSignal reads a text message and points out its warning signs: rushing you, pretending to be someone you trust, suspicious links, and asking for codes or passwords. For each sign it says why it matters and how to check safely.

**[Try it in your browser](https://cader69.github.io/ScamSignal/)**

It runs on your own computer. It never opens a link, and it never sends your message anywhere.

**No warning signs doesn't mean a message is safe.** ScamSignal points at things worth checking. It can't prove that a message is honest.

## Example

```text
$ python3 scamsignal.py examples/bank.txt
High risk

Urgency: locked, within 24 hours
  Why: Scammers rush you so you act before you stop to think.
  Check safely: Slow down. Contact the company yourself, through its app or the number on your card or bill, not the one in this message.

Request for secrets: verification code
  Why: Codes, passwords and card numbers unlock your accounts. Real banks and companies never ask for them in a text.
  Check safely: Don't send it. If you're worried, log in through the official app or call the number on the back of your card.

Impersonation (company name): wells fargo
  Why: Scammers borrow names you trust. The name alone proves nothing.
  Check safely: Open the company's own app, or type its address yourself.

Suspicious link: http://wellsfarg0-help.example/login
  Why: It spells wells fargo with numbers. The real site is wellsfargo.com.
  Check safely: Don't tap it. Open the company's app or type its address yourself.

No warning signs doesn't mean a message is safe. If you're unsure, don't reply. Contact the company or person yourself.
```

## Setup

You need Python 3.9 or newer. There's nothing else to install.

```bash
git clone https://github.com/CadeR69/ScamSignal.git
cd ScamSignal
```

## Use it in the terminal

Check a message saved in a file:

```bash
python3 scamsignal.py examples/bank.txt
```

Or start it, paste the message, then press Enter and Ctrl+D. On Windows, press Ctrl+Z and Enter instead.

```bash
python3 scamsignal.py
```

## Use it in a browser

Open [the web page](https://cader69.github.io/ScamSignal/). It runs the same `scamsignal.py` inside your browser, using [Pyodide](https://pyodide.org). To run the page from your own computer instead, start a small local server:

```bash
python3 -m http.server 8000
```

Then go to `http://localhost:8000`.

## What it looks for

| Sign                | What sets it off                                                                                                    | Points |
| ------------------- | ------------------------------------------------------------------------------------------------------------------- | ------ |
| Urgency             | "act now", "within 24 hours", "locked"                                                                              | 2      |
| Request for secrets | A sentence that asks for a password, code, PIN or card number                                                       | 3      |
| Impersonation       | A company's name, or "Dear customer"                                                                                | 1      |
| Impersonation       | "My new number"                                                                                                     | 2      |
| Suspicious link     | A bare number, a decoy before an @, letters from another alphabet, or a company's name on a site that isn't its own | 3      |
| Suspicious link     | A short link, or a link that doesn't match the company the message names                                            | 2      |

The points add up. 1 or 2 is low risk, 3 to 5 is medium, and 6 or more is high.

The signs follow the Federal Trade Commission's advice on [avoiding scams](https://consumer.ftc.gov/articles/how-avoid-scam) and [spam texts](https://consumer.ftc.gov/articles/how-recognize-and-report-spam-text-messages).

## Privacy

- Nothing you paste is saved, logged or sent.
- The Python code uses only the standard library and never loads anything that can reach the internet. Two tests check this.
- The web page downloads Pyodide from jsDelivr, so jsDelivr can see that someone opened the page. It never sees the message. The page's security policy blocks requests to any other site.
- GitHub hosts the page and [logs visitors' IP addresses](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages#data-collection) for security. It never sees the message either.
- Every message in this repository is made up, and there are no keys or passwords in it.

## Limitations

- It follows rules. It doesn't understand a message, so a scam with none of these signs gets through. "Can you send me $200 in gift cards?" gets no warning, and neither does "Reply within a few hours."
- Ordinary messages can set it off. "I locked the door" counts as urgency, and naming a company always adds a point. An honest warning like "We will never text you to confirm your password" gets flagged too.
- It knows 13 companies and one main US site for each. A company's other real sites can get flagged.
- It reads English only.
- It can't read a screenshot or a QR code.
- It can't say where a short link goes, because it never opens one.
- The web page downloads about 6 MB on the first visit, because it brings Python along.

## Tests

```bash
python3 -m unittest -v
```

There are 30 tests. They cover every sign, the points, the four sample messages, a broken link, an empty message and running with the network blocked. Fake links use [`.example`](https://www.rfc-editor.org/rfc/rfc2606.html) addresses and [`192.0.2.x`](https://www.rfc-editor.org/rfc/rfc5737.html) numbers, which are reserved and never reach a real site.

## Sources

The docs behind each part:

- **The Python checks:** [search patterns](https://docs.python.org/3/library/re.html#regular-expression-syntax), [`re.search`](https://docs.python.org/3/library/re.html#re.search), [functions](https://docs.python.org/3/tutorial/controlflow.html#defining-functions), [type hints](https://docs.python.org/3/tutorial/controlflow.html#function-annotations), [lists](https://docs.python.org/3/tutorial/datastructures.html#more-on-lists), [`urlsplit`](https://docs.python.org/3/library/urllib.parse.html#urllib.parse.urlsplit)
- **Finding the page's pieces:** [`querySelector`](https://developer.mozilla.org/en-US/docs/Web/API/Document/querySelector), [ID selectors](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Selectors/ID_selectors), [`const`](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Statements/const), [`let`](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Statements/let)
- **Running Python in the browser:** [Pyodide setup](https://pyodide.org/en/stable/usage/quickstart.html#setup), [its file system](https://pyodide.org/en/stable/usage/file-system.html), [`pyimport`](https://pyodide.org/en/stable/usage/api/js-api.html#pyodide.pyimport), [async functions](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Statements/async_function), [`await`](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Operators/await), [`fetch`](https://developer.mozilla.org/en-US/docs/Web/API/Window/fetch), [`text()`](https://developer.mozilla.org/en-US/docs/Web/API/Response/text), [`disabled`](https://developer.mozilla.org/en-US/docs/Web/API/HTMLButtonElement/disabled), [`try...catch`](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Statements/try...catch)
- **Showing the report:** [`addEventListener`](https://developer.mozilla.org/en-US/docs/Web/API/EventTarget/addEventListener), [`value`](https://developer.mozilla.org/en-US/docs/Web/API/HTMLTextAreaElement/value), [`JSON.parse`](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/JSON/parse), [`textContent`](https://developer.mozilla.org/en-US/docs/Web/API/Node/textContent), [`hidden`](https://developer.mozilla.org/en-US/docs/Web/API/HTMLElement/hidden), [`dataset`](https://developer.mozilla.org/en-US/docs/Web/API/HTMLElement/dataset), [`for...of`](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Statements/for...of), [templates](https://developer.mozilla.org/en-US/docs/Web/API/HTMLTemplateElement/content), [`cloneNode`](https://developer.mozilla.org/en-US/docs/Web/API/Node/cloneNode), [`append`](https://developer.mozilla.org/en-US/docs/Web/API/Element/append), [`replaceChildren`](https://developer.mozilla.org/en-US/docs/Web/API/Element/replaceChildren), [`focus`](https://developer.mozilla.org/en-US/docs/Web/API/HTMLElement/focus)
- **The page:** [`<wbr>`](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/wbr), [the Open Graph protocol](https://ogp.me/)

## AI help

I planned this project with Claude, an AI assistant. I typed the urgency and secrets checks in `scamsignal.py` and about half of `app.js` myself, with its guidance. Claude wrote the rest of the code, the tests, this README and the preview picture. I read through `scamsignal.py` with it, part by part, and tested the page as we built it.
