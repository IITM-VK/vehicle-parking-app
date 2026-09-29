<!-- ✅ Navbar.vue (Authenticated User Header) -->
<template>
    <nav class="navbar navbar-expand-lg navbar-dark bg-dark px-3">
        <router-link class="navbar-brand d-flex align-items-center" to="/user/dashboard">
        <img src="../assets/logo.jpg" alt="logo" class="rounded-circle me-2" style="width: 50px; height: 50px" />
        </router-link>

        <button
        class="navbar-toggler"
        type="button"
        data-bs-toggle="collapse"
        data-bs-target="#navbarNav"
        aria-controls="navbarNav"
        aria-expanded="false"
        aria-label="Toggle navigation"
        >
        <span class="navbar-toggler-icon"></span>
        </button>

        <div class="collapse navbar-collapse" id="navbarNav">
        <ul class="navbar-nav me-auto mb-2 mb-lg-0">
            <li class="nav-item">
            <router-link class="nav-link" to="/user/dashboard">Dashboard</router-link>
            </li>
            <li class="nav-item">
            <router-link class="nav-link" to="/summary">Summary</router-link>
            </li>
            <li class="nav-item">
            <router-link class="nav-link" to="/user/book">Book Parking</router-link>
            </li>
        </ul>

        <span class="navbar-text text-light me-3">Welcome, {{ username }}</span>

        <router-link :to="{name: 'UserProfile'}">
            <img :src="userProfileImage" alt="Profile" class="rounded-circle border border-white" style="width: 50px; height: 50px" />
        </router-link>

        <button @click="logout" class="btn btn-sm btn-outline-light ms-3">Logout</button>
        </div>
    </nav>
</template>

<script>
import { useAuthStore } from '@/store/auth'
import { storeToRefs } from 'pinia'
import { computed } from 'vue'
import { getNotifications } from '@/services/api'


export default {
    setup() {
        const auth = useAuthStore()
        const { user } = storeToRefs(auth)
        const username = computed(() => user.value?.username || 'User')

        const userProfileImage = computed(() => {
            return user.value?.profile_image_url
                ? user.value.profile_image_url
                : require('@/assets/default_pic.jpg')
        })
        const logout = () => {
        auth.logout()
        }
        
        const unreadCount = ref(0)
        onMounted(async () => {
            const { data } = await getNotifications()
            unreadCount.value = data.unread || 0
        })
        return { username, userProfileImage, logout, unreadCount }
    }
}
</script>

<style scoped>
    .navbar {
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
    z-index: 1000;
    }
    .navbar-brand img {
    object-fit: cover;
    }
    img.rounded-circle {
    object-fit: cover;
    border: 2px solid white;
    box-shadow: 0 0 6px rgba(0, 0, 0, 0.2);
    }
</style>