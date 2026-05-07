function loadProducts() {
    fetch('/admin/products/delete-list')
        .then(res => res.json())
        .then(data => {
            var table = document.getElementById("productTable");
            table.innerHTML = '';

            if (data.length === 0) {
                table.innerHTML = `<tr><td colspan="3">No products found</td></tr>`;
                return;
            }

            for (var i = 0; i < data.length; i++) {
                var p = data[i];

                table.innerHTML += `
                    <tr>
                        <td>${p.product_id}</td>
                        <td>${p.name}</td>
                        <td>${p.stock}</td>
                    </tr>
                `;
            }
        });
}

function deleteProduct() {
    var productId = document.getElementById("product_id").value;

    if (!productId) {
        alert("Enter Product ID");
        return;
    }

    fetch(`/admin/product/delete/${productId}`, {
        method: 'DELETE'
    })
    .then(res => res.json())
    .then(data => {
        if (data.message) {
            alert(data.message);
            document.getElementById("product_id").value = '';
            loadProducts(); 
        } else {
            alert(data.error || "Delete failed");
        }
    });
}

loadProducts();