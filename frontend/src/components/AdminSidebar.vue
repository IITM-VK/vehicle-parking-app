<template>
    <aside class="admin-sidebar bg-white border-end p-3 position-fixed h-100">
        <nav class="nav flex-column">
        <router-link class="nav-link" to="/admin/dashboard">Dashboard</router-link>
        <router-link class="nav-link" to="/admin/lots">Lot Management</router-link>
        <router-link class="nav-link" to="/admin/users">User Management</router-link>
        <router-link class="nav-link" to="#">Subscriptions</router-link>
        <router-link class="nav-link" to="#">Feedback</router-link>
        <router-link class="nav-link" to="/admin/summary">Summary</router-link>
        </nav>
    </aside>
</template>

<script setup></script>

<style scoped>
.admin-sidebar {
    top: 64px; /* same as header height */
    width: 250px;
    z-index: 1040;
}
.nav-link {
    font-weight: 500;
    color: #333;
    margin-bottom: 10px;
}
.nav-link:hover {
    color: #0d6efd;
}
</style>
