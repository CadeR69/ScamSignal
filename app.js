// Runs scamsignal.py in the browser and shows its report.

const text = document.querySelector("#message")

const button = document.querySelector("#check-button")

const statusLine = document.querySelector("#status")

const results = document.querySelector("#results")

const risk = document.querySelector("#risk")

const findings = document.querySelector("#findings")

const note = document.querySelector("#note")

const findingTemplate = document.querySelector("#finding-template")

let scamsignal

async function start() {
    button.disabled = true
    try {
        const pyodide = await loadPyodide()
        const answer = await fetch("scamsignal.py")
        const code = await answer.text()
        pyodide.FS.writeFile("scamsignal.py", code)
        scamsignal = pyodide.pyimport("scamsignal")
        button.disabled = false
        statusLine.textContent = "Ready. Paste a message."
    } catch (error) {
        console.error(error)
        text.disabled = true
        statusLine.textContent = "This page couldn't get ready. Try reloading it, or use the terminal version: see the README below."
    }
}

start()

function showReport() {
    const jsonText = scamsignal.to_json(text.value)
    const report = JSON.parse(jsonText)
    risk.textContent = report.risk
    note.textContent = report.note
    results.hidden = false
    results.dataset.risk = report.risk
    findings.replaceChildren()
    for (const reason of report.findings) {
        const copy = findingTemplate.content.cloneNode(true)
        copy.querySelector(".sign").textContent = reason.sign
        copy.querySelector(".evidence").textContent = reason.evidence
        copy.querySelector(".why").textContent = reason.why
        copy.querySelector(".check").textContent = reason.check
        findings.append(copy)
    }
    risk.focus()
}

button.addEventListener("click", showReport)