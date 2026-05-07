function loadProducts(searchValue = "") {

    let url = "/products";

    if (searchValue) {
        url += "?search=" + encodeURIComponent(searchValue);
    }

    fetch(url)
    .then(res => res.json())
    .then(data => {

        const container = document.getElementById("product-container");
        container.innerHTML = "";

        if (data.products.length === 0) {
            container.innerHTML = "<h3>No products found</h3>";
            return;
        }

        for (let product of data.products) {

            let image = "";
            if (product.images_link && product.images_link.length > 0) {
                image = product.images_link[0];
            } else {
                image = "https://picsum.photos/200";
            }

            container.innerHTML += `
                <div class="card" onclick="viewProduct(${product.product_id})">
                    <img src="${image}">
                    <h3>${product.name}</h3>
                    <p>Price: ₹${product.price}</p>
                    <p>Rating: ${product.avg_rating || 0}</p>
                </div>
            `;
        }
    });
}


function searchProducts() {
    const searchValue = document.getElementById("searchInput").value.trim();
    loadProducts(searchValue);
}

loadProducts();



function add2cart(product_id){
    fetch("/cart/add",{
        method:"POST",
        headers:{"Content-Type":"application/json"},
        body:JSON.stringify({
            product_id:product_id,
            quantity:1
        })

    })
    .then(res=>res.json()).then(data=>{alert(data.message);updateCartCount(); })
}

function updateCartCount(){
    fetch('/cart')
    .then(res => res.json())
    .then(data => {
        var totalCount = 0;
         for(var i = 0; i < data.items.length; i++){
            totalCount += 1;
        }
        document.getElementById("cart-count").innerText = totalCount;
    });
}

updateCartCount();



fetch('/recommend/home')
.then(res => res.json())
.then(data => {

    var container = document.getElementById('recommend-container')

    for (var i = 0; i < data.length; i++) {

        var product = data[i]

        var image = ""
        if (product.images_link && product.images_link.length > 0) {
            image = product.images_link[0]
        } else {
            image = "https://picsum.photos/200"
        }

        container.innerHTML += `
        <div class="card" onclick="viewProduct(${product.product_id})">
            <img src="${image}">
            <h3>${product.name}</h3>
            <p>price: ${product.price}</p>
            <p>rating: ${product.avg_rating || 0}</p>
        </div>
        `
    }

})