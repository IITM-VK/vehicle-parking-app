<template>
    <div class="d-flex">
        <!-- Sidebar -->
        <AdminSidebar />

        <div class="flex-grow-1">
        <!-- Header -->
        <AdminHeader @logout="logout"/>

        <div class="container mt-4">
            <h4>Spot Details</h4>

            <div v-if="loading" class="text-center py-5">
            <div class="spinner-border text-primary"></div>
            </div>

            <div v-else-if="spot" class="card p-4 shadow-sm">
            <h5 class="mb-3">Spot: {{ spot.spot_number }}</h5>

            <p><strong>Status:</strong> <span class="text-capitalize">{{ spot.status }}</span></p>
            <p><strong>Type:</strong> {{ spot.spot_type }}</p>

            <div v-if="spot.vehicle">
                <hr />
                <h6 class="mt-3">Vehicle Information:</h6>
                <p><strong>License Plate:</strong> {{ spot.vehicle.license_plate }}</p>
                <p><strong>Brand:</strong> {{ spot.vehicle.brand }}</p>
                <p><strong>Model:</strong> {{ spot.vehicle.model }}</p>
                <p><strong>Color:</strong> {{ spot.vehicle.color }}</p>
                <p><strong>Type:</strong> {{ spot.vehicle.vehicle_type }}</p>
            </div>

            <div v-if="spot.user">
                <hr />
                <h6 class="mt-3">User Information:</h6>
                <p><strong>User ID:</strong> {{ spot.user.id }}</p>
                <p><strong>Name:</strong> {{ spot.user.name }}</p>
                <p><strong>Email:</strong> {{ spot.user.email }}</p>
            </div>

            <router-link to="/admin/lots" class="btn btn-secondary mt-4">
                ← Back to Lots
            </router-link>
            </div>

            <div v-else class="alert alert-danger">
            Failed to load spot details.
            </div>
        </div>
        </div>
    </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { getSpotDetail } from '@/services/api'
import AdminSidebar from '@/components/AdminSidebar.vue'
import AdminHeader from '@/components/AdminHeader.vue'
import { useAuthStore } from '@/store/auth'

const route = useRoute()
const spotId = route.params.spotId
const spot = ref(null)
const loading = ref(true)
const authStore = useAuthStore()

const fetchSpotDetails = async () => {
    try {
        const res = await getSpotDetail(spotId)
        spot.value = res.data.spot
        loading.value = false
    } catch (err) {
        loading.value = false
        toast.error('Failed to fetch spot details')
        console.error(err)
    }
}

const logout = () => {
    authStore.logout()
}

onMounted(fetchSpotDetails)
</script>

<style scoped>
.container {
    padding-top: 64px;
    margin-left: 16rem; /* Align with sidebar */
}
</style>
