<template>
    <header class="d-flex justify-content-between align-items-center p-3 bg-light border-bottom">
        <h3 class="ms-3">Parkary</h3>
        <div class="me-3">
        <router-link to="/register" class="btn btn-outline-primary me-2">Sign Up</router-link>
        <router-link to="/login" class="btn btn-primary">Sign In</router-link>
        </div>
    </header>
</template>

<script>
export default { name: 'Header' }
</script>