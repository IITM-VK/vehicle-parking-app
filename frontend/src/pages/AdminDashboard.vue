<template>
    <div class="admin-dashboard bg-light min-vh-100">
        <!-- Top Navbar -->
        <AdminHeader @search="handleSearch" @logout="logout" />

        <div class="d-flex">
        <!-- Sidebar -->
        <AdminSidebar />

        <!-- Main Content -->
        <main class="flex-grow-1 px-4 pt-4" style="margin-left: 250px; margin-top: 64px;">
            <!-- Summary Cards -->
            <div class="row g-4 mb-4">
            <div class="col-md-3" v-for="(value, label) in summaryCards" :key="label">
                <div class="card shadow h-100">
                <div class="card-body">
                    <div class="d-flex align-items-center">
                    <div class="me-3 fs-3 text-primary">
                        <i class="bi bi-bar-chart-fill"></i>
                    </div>
                    <div>
                        <h6 class="mb-1">{{ label }}</h6>
                        <h4 class="fw-bold">{{ value }}</h4>
                    </div>
                    </div>
                </div>
                </div>
            </div>
            </div>

            <!-- Reservations Section -->
            <section class="mb-5">
            <h4 class="mb-3 fw-semibold">Reservations</h4>

            <!-- Filters -->
            <div class="card p-3 mb-4">
                <div class="row g-2">
                <div class="col-md-2">
                    <input v-model="filters.user_id" type="number" placeholder="User ID" class="form-control" />
                </div>
                <div class="col-md-2">
                    <input v-model="filters.status" type="text" placeholder="Status" class="form-control" />
                </div>
                <div class="col-md-2">
                    <input v-model="filters.lot_id" type="number" placeholder="Lot ID" class="form-control" />
                </div>
                <div class="col-md-2">
                    <input v-model="filters.start_date" type="date" class="form-control" />
                </div>
                <div class="col-md-2 d-flex gap-2">
                    <button @click="fetchReservations" class="btn btn-primary w-50">Apply</button>
                    <button @click="clearFilters" class="btn btn-secondary w-50">Clear</button>
                </div>
                </div>
            </div>

            <!-- Table -->
            <div class="table-responsive card p-3">
                <table class="table table-bordered table-hover">
                <thead class="table-light">
                    <tr>
                    <th>#</th>
                    <th>User ID</th>
                    <th>Lot</th>
                    <th>Spot</th>
                    <th>Vehicle</th>
                    <th>Start</th>
                    <th>End</th>
                    <th>Status</th>
                    <th>₹ Cost</th>
                    </tr>
                </thead>
                <tbody>
                    <tr v-for="(r, i) in reservations" :key="r.id">
                    <td>{{ i + 1 }}</td>
                    <td>{{ r.user_id }}</td>
                    <td>{{ r.lot }}</td>
                    <td>{{ r.spot_number }}</td>
                    <td>{{ r.vehicle }}</td>
                    <td>{{ formatDate(r.start_time) }}</td>
                    <td>{{ formatDate(r.end_time) }}</td>
                    <td class="text-capitalize">{{ r.status }}</td>
                    <td>₹{{ r.total_cost }}</td>
                    </tr>
                </tbody>
                </table>
            </div>
            </section>

            <!-- Activity Section -->
            <section>
            <h4 class="mb-3 fw-semibold">Recent Activity</h4>
            <div class="card">
                <ul class="list-group list-group-flush">
                <li v-for="log in activityLogs" :key="log.id" class="list-group-item">
                    <strong>User {{ log.user_id }}</strong> → {{ log.action_type }}:
                    <em>{{ log.summary }}</em> on <b>{{ log.table }}</b> at {{ log.timestamp }}
                </li>
                </ul>
            </div>
            </section>

            <!-- Heatmap Section -->
            <section class="mb-5">
                <h4 class="mb-3 fw-semibold">Spot Heatmap</h4>
                <div v-if="loadingHeatmap" class="text-muted">Loading heatmap...</div>
                <div v-else v-for="lot in lotsWithSpots" :key="lot.id" class="mb-4 card p-3">
                    <h6 class="mb-2">{{ lot.name }} <small class="text-muted">({{ lot.city }})</small></h6>
                    <div style="display:flex; flex-wrap:wrap; gap:4px">
                        <div
                            v-for="spot in lot.spots" :key="spot.id"
                            :title="`${spot.spot_number} · ${spot.spot_type} · ${spot.status}`"
                            :style="{
                                width:'30px', height:'30px', borderRadius:'5px', cursor:'pointer',
                                background: spot.status==='available' ? '#4ec994'
                                        : spot.status==='reserved'  ? '#f5a623' : '#e05c5c'
                            }"
                            @click="$router.push(`/admin/spots/${spot.id}`)"
                        ></div>
                    </div>
                    <div class="small text-muted mt-1">🟢 Available   🟠 Reserved   🔴 Occupied</div>
                </div>
            </section>
        </main>
        </div>
    </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import AdminHeader from '@/components/AdminHeader.vue'
import AdminSidebar from '@/components/AdminSidebar.vue'
import { getAdminDashboard, getAdminReservations, getActivityLogs, getAllLots, getLotSpots } from '@/services/api'
import { useAuthStore } from '@/store/auth'
import { toast } from 'vue3-toastify'

const dashboard = ref({})
const reservations = ref([])
const activityLogs = ref([])
const loading = ref(true)
const lotsWithSpots = ref([])
const loadingHeatmap = ref(false)

const filters = ref({
    user_id: '',
    status: '',
    lot_id: '',
    start_date: ''
})

const formatDate = (dateStr) => {
    const utc = new Date(dateStr)
    return utc.toLocaleString('en-IN', {
        timeZone: 'Asia/Kolkata',
        hour12: true,
        year: 'numeric',
        month: 'short',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit'
    })
}

const summaryCards = ref({
    'Total Users': 0,
    'Total Lots': 0,
    'Active Subs': 0,
    'Revenue Today': 0,
    'Ongoing': 0,
    'Completed Today': 0,
    'Cancelled Today': 0,
    'Total Spots': 0
})

const fetchDashboard = async () => {
    loading.value = true
    try {
        const res = await getAdminDashboard()
        const d = res.data.data
        dashboard.value = d
        Object.assign(summaryCards.value, {
        'Total Users': d.total_users,
        'Total Lots': d.total_lots,
        'Active Subs': d.active_subscriptions,
        'Revenue Today': `₹${d.revenue_today}`,
        'Ongoing': d.ongoing_reservations,
        'Completed Today': d.completed_today,
        'Cancelled Today': d.cancelled_today,
        'Total Spots': d.total_spots
        })
    } catch (err) {
        toast.error('Dashboard fetch failed:', err)
    } finally {
        loading.value = false
    }
}

const fetchReservations = async () => {
    loading.value = true
    try {
        const res = await getAdminReservations({ params: filters.value })
        reservations.value = res.data.reservations || []
    } catch (err) {
        toast.error('Reservations fetch failed:', err)
    } finally {
        loading.value = false
    }
}

const fetchActivityLogs = async () => {
    loading.value = true
    try {
        const res = await getActivityLogs()
        activityLogs.value = res.data.logs || []
    } catch (err) {
        toast.error('Activity fetch failed:', err)
    } finally {
        loading.value = false
    }
}

const fetchHeatmap = async () => {
    loadingHeatmap.value = true
    try {
        const { data } = await getAllLots()
        lotsWithSpots.value = await Promise.all(
            (data.lots || []).map(async lot => {
                const { data: sd } = await getLotSpots(lot.id)
                return { ...lot, spots: sd.spots || [] }
            })
        )
    } finally { loadingHeatmap.value = false }
}

const clearFilters = () => {
    filters.value = {
        user_id: '',
        status: '',
        lot_id: '',
        start_date: '',
        end_date: ''
    }
    fetchReservations()
}

const handleSearch = (query) => {
    if (!query.trim()) { fetchReservations(); return }
    const q = query.toLowerCase()
    reservations.value = reservations.value.filter(r =>
        r.lot?.toLowerCase().includes(q) ||
        r.vehicle?.toLowerCase().includes(q) ||
        String(r.user_id).includes(q)
    )
}

const logout = () => {
    const auth = useAuthStore()
    auth.logout()
}

onMounted(() => {
    fetchDashboard()
    fetchReservations()
    fetchActivityLogs()
    fetchHeatmap()
})
</script>

<style scoped>
.admin-dashboard main {
    padding-top: 80px;
}
.card {
    border-radius: 0.5rem;
}
.table th,
.table td {
    vertical-align: middle;
}
</style>
