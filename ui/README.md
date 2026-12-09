# Web interface: how to run

1. Start the API (see the root README). In Codespaces, set port 8000 to **Public**.
2. Put that URL in `config.js` (`API_URL`). This is the only setting.
3. From the repository root: `python -m http.server 5500 --directory ui`
4. Open <http://localhost:5500>.

Plain HTML, CSS and JavaScript; nothing to install or build.
