<template>
    <div class="dashboard">
        <Navbar />

        <div class="container py-4">
        <div class="d-flex justify-content-between align-items-center mb-3">
            <h3 class="text-primary">📊 User Analytics Summary</h3>
            <select class="form-select w-auto" v-model="interval" @change="fetchAnalytics">
            <option value="daily">Daily</option>
            <option value="weekly">Weekly</option>
            <option value="monthly">Monthly</option>
            </select>
        </div>

        <!-- Line + Bar -->
        <div class="row g-4 mb-4">
            <div class="col-md-6">
            <div class="card shadow-sm">
                <div class="card-body">
                <h5 class="card-title">Reservations Over Time</h5>
                <LineChart
                    v-if="chartData.reservations"
                    :chart-data="chartData.reservations"
                    :options="lineOptions"
                    height="300"
                />
                <p v-else class="text-muted">No reservation data available.</p>
                </div>
            </div>
            </div>

            <div class="col-md-6">
            <div class="card shadow-sm">
                <div class="card-body">
                <h5 class="card-title">Subscriptions Over Time</h5>
                <BarChart
                    v-if="chartData.subscriptions"
                    :chart-data="chartData.subscriptions"
                    :options="barOptions"
                    height="300"
                />
                <p v-else class="text-muted">No subscription data available.</p>
                </div>
            </div>
            </div>
        </div>

        <!-- Pie + Comparison -->
        <div class="row mb-4">
            <div class="col-md-6">
            <div class="card shadow-sm">
                <div class="card-body">
                <h5 class="card-title">Revenue Distribution</h5>
                <PieChart
                    v-if="chartData.revenue"
                    :chart-data="chartData.revenue"
                    :options="pieOptions"
                    height="300"
                />
                <p v-else class="text-muted">No revenue data available.</p>
                </div>
            </div>
            </div>

            <div class="col-md-6">
            <div class="card shadow-sm">
                <div class="card-body">
                <h5 class="card-title">Last Month vs This Month</h5>
                <BarChart
                    v-if="chartData.comparison"
                    :chart-data="chartData.comparison"
                    :options="compareOptions"
                    height="300"
                />
                <p v-else class="text-muted">Not enough data for comparison.</p>
                </div>
            </div>
            </div>
        </div>
        </div>

        <Footer />
    </div>
</template>

<script>
import Navbar from '@/components/Navbar.vue'
import Footer from '@/components/Footer.vue'
import { getUserAnalytics } from '@/services/api'
import LineChart from '@/components/LineChart.vue'
import BarChart from '@/components/BarChart.vue'
import PieChart from '@/components/PieChart.vue'
import { Chart, registerables } from 'chart.js'
Chart.register(...registerables)

export default {
    components: { Navbar, Footer, LineChart, BarChart, PieChart },
    data() {
        return {
        interval: 'weekly',
        chartData: {
            reservations: null,
            subscriptions: null,
            revenue: null,
            comparison: null
        },
        lineOptions: {
            responsive: true,
            plugins: { legend: { display: false } },
            scales: {
            x: { title: { display: true, text: 'Date' } },
            y: { title: { display: true, text: 'Count' } }
            }
        },
        barOptions: {
            responsive: true,
            plugins: { legend: { display: false } },
            scales: {
            x: { title: { display: true, text: 'Date' } },
            y: { title: { display: true, text: 'Count' } }
            }
        },
        pieOptions: {
            responsive: true,
            plugins: { legend: { position: 'bottom' } }
        },
        compareOptions: {
            responsive: true,
            plugins: { legend: { position: 'bottom' } },
            scales: {
            x: { title: { display: true, text: 'Metric' } },
            y: { title: { display: true, text: 'Count' } }
            }
        }
        }
    },
    methods: {
        async fetchAnalytics() {
        const [res1, res2, res3] = await Promise.all([
            getUserAnalytics('reservations', this.interval),
            getUserAnalytics('subscriptions', this.interval),
            getUserAnalytics('revenue', this.interval)
        ])

        this.chartData.reservations = res1?.labels?.length
            ? {
                labels: res1.labels,
                datasets: [{ label: 'Reservations', data: res1.values, borderColor: '#0d6efd', fill: false }]
            }
            : null

        this.chartData.subscriptions = res2?.labels?.length
            ? {
                labels: res2.labels,
                datasets: [{ label: 'Subscriptions', data: res2.values, backgroundColor: '#198754' }]
            }
            : null

        this.chartData.revenue = res3?.labels?.length
            ? {
                labels: res3.labels,
                datasets: [{
                label: 'Revenue',
                data: res3.values,
                backgroundColor: ['#ffc107', '#0d6efd', '#20c997', '#dc3545', '#6f42c1', '#198754']
                }]
            }
            : null

        this.chartData.comparison = this.generateComparison([res1, res2, res3])
        },

        generateComparison([res1, res2, res3]) {
        const lastIndex = res1?.values?.length - 1
        const prevIndex = lastIndex - 1

        if (prevIndex < 0) return null

        return {
            labels: ['Reservations', 'Revenue', 'Subscriptions'],
            datasets: [
            {
                label: 'Last Interval',
                data: [
                res1.values?.[prevIndex] || 0,
                res3.values?.[prevIndex] || 0,
                res2.values?.[prevIndex] || 0
                ],
                backgroundColor: '#6c757d'
            },
            {
                label: 'Current Interval',
                data: [
                res1.values?.[lastIndex] || 0,
                res3.values?.[lastIndex] || 0,
                res2.values?.[lastIndex] || 0
                ],
                backgroundColor: '#0d6efd'
            }
            ]
        }
        }
    },
    mounted() {
        this.fetchAnalytics()
    }
}
</script>

<style scoped>
.dashboard {
    background-color: #f8f9fa;
}
.card-title {
    font-weight: 600;
    color: #333;
}
</style>
