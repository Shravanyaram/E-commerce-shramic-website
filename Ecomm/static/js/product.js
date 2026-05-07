function loadproduct(){
    fetch('/product/'+productId).then(res=>res.json()).then(product=>{
        var container=document.getElementById('product-container')

        var image=""
        if (product.images_link && product.images_link.length>0){
            image=product.images_link[0]}
        else{image="https://picsum.photos/300"}
        
        container.innerHTML = `
<div class="product-wrapper">

    <div class="product-image">
        <img src="${image}" width="300">
    </div>

    <div class="product-details">
        <h2>${product.name}</h2>

        <div class="rating">
            ${generateStars(product.avg_rating)}
            <span>(${product.avg_rating || 0})</span>
        </div>

        <h3>₹${product.price}</h3>

        <p>${product.description}</p>

        <div class="btn-group">
            <button onclick="addToCart(${product.product_id})">
                Add to Cart
            </button>

            <button onclick="buyNow(${product.product_id})">
                Buy Now
            </button>
        </div>
    </div>

</div>

<hr>

<div id="review-section"></div>
`
        }
    )
}


function addToCart(product_id){
    fetch("/cart/add",{
        method:"POST",
        headers:{"Content-Type":"application/json"},
        body:JSON.stringify({
            product_id:product_id,
            quantity:1
        })
    })
    .then(res=>res.json())
    .then(data=>alert(data.message))
}

function generateStars(rating){

    var stars = ""
    var fullStars = Math.floor(rating)

    for(var i=0; i<5; i++){
        if(i < fullStars){
            stars += "★"
        } else {
            stars += "☆"
        }
    }

    return `<span style="color:gold; font-size:18px;">${stars}</span>`
}


function buyNow(product_id){
    fetch('/cart/add',{
        method:'POST',
        headers:{"Content-Type":"application/json"},
        body:JSON.stringify({
            product_id:product_id,
            quantity:1
        })
    }).then(res=>res.json()).then(data=>{
        if(data.message){
            window.location.href="/checkout-page"
        }
        else{
            alert(data.error)
        }
    })

}


function loadRecommendations() {

    fetch('/recommend/product/' + productId)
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
            <div class="card" onclick="window.location='/product-page/${product.product_id}'">
                <img src="${image}">
                <h4>${product.name}</h4>
                <p>₹${product.price}</p>
            </div>
            `
        }
    })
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

loadproduct()
loadRecommendations()

