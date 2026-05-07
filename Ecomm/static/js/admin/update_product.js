async function updateProduct() {
    const productId = document.getElementById("productId").value;

    const payload = {};
    if (name.value) payload.name = name.value;
    if (price.value) payload.price = Number(price.value);
    if (stock.value) payload.stock = Number(stock.value);

    const res = await fetch(`/admin/product/update/${productId}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        credentials: "include",
        body: JSON.stringify(payload)
    });

    const data = await res.json();
    document.getElementById("message").innerText = data.message || data.error;
}