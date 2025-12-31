console.log("POPUP JS LOADED");

document.getElementById("searchForm").addEventListener("submit", async (e) => {
    e.preventDefault(); // 🔴 IMPORTANT

    const query = document.getElementById("query").value.trim();
    console.log("Query:", query);

    if (!query) {
        alert("Please enter a query");
        return;
    }

    try {
        const response = await fetch("http://127.0.0.1:8170/query", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ query })
        });

        const data = await response.json();
        console.log("API response:", data);

        if (data.search_url) {
            chrome.tabs.create({ url: data.search_url });
        } else {
            alert("search_url not returned");
        }

    } catch (err) {
        console.error("Error:", err);
        alert("Failed to search");
    }
});
