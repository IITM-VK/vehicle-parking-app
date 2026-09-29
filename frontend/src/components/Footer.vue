<template>
    <footer class="bg-light py-3 border-top">
        <div class="container d-flex justify-content-between align-items-center">
        <div>
            <router-link to="/" class="me-3">Home</router-link>
            <a href="#">About</a>
            <a href="#" class="ms-3">Contact Us</a>
        </div>
        <div>© Parkary. All rights reserved.</div>
        <div>
            <a href="mailto:example@gmail.com" class="me-2">📧</a>
            <a href="https://instagram.com" class="me-2">📷</a>
            <a href="https://linkedin.com" class="me-2">💼</a>
            <a href="https://github.com" class="me-2">🐙</a>
        </div>
        </div>
    </footer>
</template>

<script>
export default { name: 'Footer' }
</script>