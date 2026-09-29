self.addEventListener("install", function (event) {
console.log("Service Worker installing.");
});

self.addEventListener("fetch", function (event) {
if (event.request.mode === "navigate") {
    event.respondWith(
    fetch(event.request).catch(() =>
        caches.match("/")
    )
    );
}
});
