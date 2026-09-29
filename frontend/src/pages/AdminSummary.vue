<template>
    <div class="d-flex">
        <AdminSidebar />
        <div class="flex-grow-1">
        <AdminHeader @logout="logout" />

        <main class="flex-grow-1 px-4 pt-4" style="margin-left: 250px; margin-top: 64px;">
            <div class="container-fluid py-4">
            <h3 class="mb-4">Admin Summary</h3>

            <!-- Spot Utilization -->
            <div class="mb-5">
                <h5>Spot Utilization</h5>
                <div class="progress" style="height: 30px">
                <div
                    class="progress-bar"
                    role="progressbar"
                    :style="{ width: utilization.toFixed(1) + '%' }"
                    :aria-valuenow="utilization.toFixed(1)"
                    aria-valuemin="0"
                    aria-valuemax="100"
                >
                    {{ utilization.toFixed(1) }}%
                </div>
                </div>
            </div>

            <!-- Revenue Per Lot -->
            <div class="mb-5" v-if="barChartData.datasets.length > 0">
                <h5>Revenue Per Lot</h5>
                <Bar :data="barChartData" :options="chartOptions" />
            </div>

            <!-- Revenue Trend -->
            <div v-if="lineChartData.datasets.length > 0">
                <h5>Revenue Trend (Daily)</h5>
                <Line :data="lineChartData" :options="chartOptions" />
            </div>
            </div>
        </main>
        </div>
    </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import AdminHeader from '@/components/AdminHeader.vue'
import AdminSidebar from '@/components/AdminSidebar.vue'
import { getAdminDashboard, getAdminAnalytics } from '@/services/api'
import { useAuthStore } from '@/store/auth'
import { Bar, Line} from 'vue-chartjs'
import {
    Chart as ChartJS,
    Title,
    Tooltip,
    Legend,
    BarElement,
    LineElement,
    CategoryScale,
    LinearScale,
    PointElement,
    Filler
} from 'chart.js'

// Chart.js registration
ChartJS.register(
    Title,
    Tooltip,
    Legend,
    BarElement,
    LineElement,
    CategoryScale,
    LinearScale,
    PointElement,
    Filler
)

// Reactive state
const utilization = ref(0)
const barChartData = ref({
    labels: [],
    datasets: []
})
const lineChartData = ref({
    labels: [],
    datasets: []
})

const chartOptions = {
    responsive: true,
    plugins: {
        legend: { position: 'top' },
        title: { display: false }
    }
}

// Fetch summary for spot utilization and revenue per lot
const fetchSummary = async () => {
    try {
        const res = await getAdminDashboard()
        const data = res.data.data

        // Ensure utilization is parsed correctly
        utilization.value = parseFloat(data.spot_utilization) || 0
        

        const lots = data.revenue_per_lot || []
        if (lots.length > 0) {
        const labels = lots.map(item => item.lot)
        const values = lots.map(item => item.revenue)

        barChartData.value = {
            labels,
            datasets: [{
            label: 'Revenue per Lot',
            backgroundColor: 'rgba(54, 162, 235, 0.7)',
            data: values
            }]
        }
        }
    } catch (err) {
        console.error('Failed to fetch summary:', err)
    }
}

// Fetch analytics (revenue trend)
    const fetchAnalytics = async () => {
    try {
        const res = await getAdminAnalytics('revenue', 'daily')
        const { labels = [], values = [] } = res.data || {}

        if (labels.length > 0 && values.length > 0) {
        lineChartData.value = {
            labels,
            datasets: [{
            label: 'Revenue Trend',
            borderColor: 'rgba(255, 99, 132, 1)',
            backgroundColor: 'rgba(255, 99, 132, 0.1)',
            data: values,
            fill: true
            }]
        }
        }
    } catch (err) {
        console.error('Failed to fetch analytics:', err)
    }
}

const logout = () => {
    const authStore = useAuthStore()
    authStore.logout()
}

onMounted(() => {
    fetchSummary()
    fetchAnalytics()
})
</script>
