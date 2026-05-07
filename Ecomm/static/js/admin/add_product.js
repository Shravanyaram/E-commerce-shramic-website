function parseAttributes(input) {
    const attributes = {};

    if (!input || !input.trim()) return attributes;

    input.split(",").forEach(pair => {
        const [key, value] = pair.split("=");

        if (!key || !value) return;

        const k = key.trim();
        const v = value.trim();

        if (k && v) {
            attributes[k] = v;
        }
    });

    return attributes;
}


function parseImageLinks(input) {
    if (!input || !input.trim()) return [];

    return input
        .split(",")
        .map(link => link.trim())
        .filter(link => link.length > 0);
}


document.getElementById("addProductForm").addEventListener("submit", async function (e) {
    e.preventDefault();

    const payload = {
        name: document.getElementById("name").value.trim(),
        price: Number(document.getElementById("price").value),
        category: document.getElementById("category").value,
        stock: Number(document.getElementById("stock").value),
        description: document.getElementById("description").value.trim(),
        attributes: parseAttributes(
            document.getElementById("attributes").value
        ),
        images_link: parseImageLinks(
            document.getElementById("images_link").value
        )
    };

    const messageEl = document.getElementById("message");
    messageEl.innerText = "Adding product...";

    try {
        const res = await fetch("/admin/product/add", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            credentials: "include",
            body: JSON.stringify(payload)
        });

        const data = await res.json();

        if (!res.ok) {
            messageEl.innerText = data.error || "Failed to add product";
            messageEl.style.color = "red";
            return;
        }

        messageEl.innerText = `Product added successfully (ID: ${data.product_id})`;
        messageEl.style.color = "green";

        document.getElementById("addProductForm").reset();

    } catch (err) {
        messageEl.innerText = "Server error. Please try again.";
        messageEl.style.color = "red";
        console.error(err);
    }
});