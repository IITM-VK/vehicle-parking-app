<template>
    <div class="lot-spots-container">
        <!-- Fixed Header -->
        <AdminHeader @logout="logout"/>

        <div class="d-flex">
        <!-- Fixed Sidebar -->
        <AdminSidebar />

        <!-- Main Content -->
        <main class="content-area">
            <div class="container-fluid pt-4">
            <h3 class="mb-4">Spots in Lot: {{ lot?.name || '...' }}</h3>

            <div class="row g-3">
                <div
                v-for="spot in spots"
                :key="spot.id"
                class="col-6 col-md-3"
                >
                <div
                    class="card text-white text-center cursor-pointer"
                    :class="{
                    'bg-success': spot.status === 'available',
                    'bg-warning': spot.status === 'reserved',
                    'bg-danger': spot.status === 'occupied'
                    }"
                    @click="handleSpotClick(spot)"
                >
                    <div class="card-body">
                    <h5 class="card-title">Spot {{ spot.spot_number }}</h5>
                    <p class="card-text text-capitalize">{{ spot.status }}</p>
                    </div>
                </div>
                </div>
            </div>

            <router-link to="/admin/lots" class="btn btn-secondary mt-4">
                ← Back to Lot Management
            </router-link>
            </div>
        </main>
        </div>
    </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import AdminHeader from '@/components/AdminHeader.vue'
import AdminSidebar from '@/components/AdminSidebar.vue'
import { getLotSpots, getLotById } from '@/services/api'
import { useAuthStore } from '@/store/auth'

const route = useRoute()
const router = useRouter()
const lotId = route.params.id
const lot = ref(null)
const spots = ref([])

const fetchSpots = async () => {
    try {
        const res = await getLotSpots(lotId)
        spots.value = res.data.spots
    } catch (err) {
        toast.error('Failed to fetch spots')
    }
}

const fetchLotInfo = async () => {
    try {
        const res = await getLotById(lotId)
        lot.value = res.data.lot
    } catch (err) {
        toast.error('Lot info fetch failed')
    }
}

const handleSpotClick = (spot) => {
    if (spot.status === 'occupied' || spot.status === 'reserved') {
        router.push(`/admin/spots/${spot.id}`)
    }
}

const logout = () => {
    const authStore = useAuthStore()
    authStore.logout()
}

onMounted(() => {
    fetchSpots()
    fetchLotInfo()
})
</script>

<style scoped>
.content-area {
    margin-top: 64px; /* height of AdminHeader */
    margin-left: 16rem; /* width of AdminSidebar */
    min-height: calc(100vh - 64px);
    background: #f8f9fa;
    padding: 1.5rem;
}
.cursor-pointer {
    cursor: pointer;
}
</style>
