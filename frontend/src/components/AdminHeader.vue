<template>
    <header class="navbar navbar-expand-lg navbar-light bg-white shadow-sm fixed-top px-4 d-flex justify-content-between align-items-center" style="height: 64px;">
        <div class="d-flex align-items-center">
        <img src="@/assets/logo.jpg" alt="Logo" class="rounded-circle me-2" width="60" height="60" />
        <span class="fw-semibold fs-5 text-dark">Admin Panel</span>
        </div>
        <form class="d-flex mx-3 w-50">
        <input type="search" class="form-control" placeholder="Search..." v-model="searchQuery" @keyup.enter="emitSearch" />
        </form>
        <div class="d-flex align-items-center">
        <span class="me-3 text-muted d-none d-md-block">Welcome Admin</span>
        <button @click="$emit('logout')" class="btn btn-danger btn-sm">Logout</button>
        </div>
    </header>
</template>

<script setup>
import { ref } from 'vue'
const emit = defineEmits(['search', 'logout'])
const searchQuery = ref('')
const emitSearch = () => emit('search', searchQuery.value)
</script>

<style scoped>
nav.navbar {
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
    height: 64px;
    z-index: 1050;
}
</style>
