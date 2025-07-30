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
        </main>
        </div>
    </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import AdminHeader from '@/components/AdminHeader.vue'
import AdminSidebar from '@/components/AdminSidebar.vue'
import { adminApi, authApi } from '@/services/api'

const dashboard = ref({})
const reservations = ref([])
const activityLogs = ref([])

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
    try {
        const res = await adminApi.get('/dashboard')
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
        console.error('Dashboard fetch failed:', err)
    }
}

const fetchReservations = async () => {
    try {
        const res = await adminApi.get('/reservations', { params: filters.value })
        reservations.value = res.data.reservations || []
    } catch (err) {
        console.error('Reservations fetch failed:', err)
    }
}

const fetchActivityLogs = async () => {
    try {
        const res = await adminApi.get('/activity')
        activityLogs.value = res.data.logs || []
    } catch (err) {
        console.error('Activity fetch failed:', err)
    }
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
    console.log('Search input:', query)
}

const logout = () => {
    authApi.post('/logout')
    localStorage.clear()
    window.location.href = '/login'
}

onMounted(() => {
    fetchDashboard()
    fetchReservations()
    fetchActivityLogs()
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
