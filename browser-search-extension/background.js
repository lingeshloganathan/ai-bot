chrome.commands.onCommand.addListener(async (command) => {
    if (command !== "search-with-llm") return;

    // Get active tab
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });

    if (!tab || !tab.id) return;

    // Inject script to get selected text
    chrome.scripting.executeScript(
        {
            target: { tabId: tab.id },
            func: () => window.getSelection().toString()
        },
        async (results) => {
            const selectedText = results?.[0]?.result;

            if (!selectedText) {
                // No selection → open popup instead
                chrome.action.openPopup();
                return;
            }

            try {
                const response = await fetch("http://127.0.0.1:8170/query", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ query: selectedText })
                });

                const data = await response.json();

                if (data.search_url) {
                    chrome.tabs.create({ url: data.search_url });
                }
            } catch (err) {
                console.error("Shortcut search failed:", err);
            }
        }
    );
});
