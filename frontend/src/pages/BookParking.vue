<template>
    <div>
        <Navbar />

        <div class="container py-5">
        <h3 class="mb-4 text-primary">Find and Book Parking</h3>

        <!-- Filters -->
        <div class="row g-3 mb-4">
            <div class="col-md-3">
            <input v-model="filters.city" type="text" class="form-control" placeholder="Search by City" />
            </div>
            <div class="col-md-3">
            <input v-model="filters.location" type="text" class="form-control" placeholder="Search by Location" />
            </div>
            <div class="col-md-3">
            <select v-model="filters.spotType" class="form-select">
                <option value="">All Spot Types</option>
                <option v-for="type in spotTypes" :key="type" :value="type">{{ type }}</option>
            </select>
            </div>
            <div class="col-md-3 d-flex gap-2">
                <button class="btn btn-primary w-100" @click="applyFilters">Apply Filters</button>
                <button class="btn btn-outline-secondary w-100" @click="clearFilters">Clear Filters</button>
            </div>
        </div>

        <!-- Parking Lots -->
        <div class="row">
            <div class="col-md-4 mb-4" v-for="lot in filteredLots" :key="lot.id">
            <div class="card shadow-sm h-100">
                <div class="card-body">
                <h5 class="card-title">{{ lot.name }}</h5>
                <p class="card-text">
                    <strong>Location:</strong> {{ lot.location }}<br />
                    <strong>City:</strong> {{ lot.city }}<br />
                    <strong>Pricing:</strong> ₹{{ lot.pricing_rate }} / {{ lot.pricing_model }}<br />
                    <strong>Available Spots:</strong> {{ lot.available_spots }}
                </p>
                <button class="btn btn-outline-primary w-100" @click="openBookingModal(lot)">Book</button>
                </div>
            </div>
            </div>
        </div>
        </div>

        <!-- Booking Modal -->
        <div class="modal fade" id="bookingModal" tabindex="-1" aria-hidden="true" ref="bookingModal">
        <div class="modal-dialog">
            <div class="modal-content">
            <form @submit.prevent="submitBooking">
                <div class="modal-header">
                <h5 class="modal-title">Book Spot at {{ selectedLot.name }}</h5>
                <button type="button" class="btn-close" @click="closeBookingModal"></button>
                </div>
                <div class="modal-body">
                <div class="mb-2">
                    <label class="form-label">Vehicle</label>
                    <select v-model="bookingForm.vehicle_id" class="form-select" required>
                    <option value="" disabled>Select your vehicle</option>
                    <option v-for="v in vehicles" :value="v.id" :key="v.id">{{ v.license_plate }}</option>
                    </select>
                </div>
                <div class="mb-2">
                    <label class="form-label">Spot Type</label>
                    <select v-model="bookingForm.spot_type" class="form-select" required>
                    <option v-for="type in spotTypes" :key="type" :value="type">{{ type }}</option>
                    </select>
                </div>
                <div class="mb-2">
                    <label class="form-label">Start Time (Your local time)</label>
                    <input type="datetime-local" class="form-control" v-model="bookingForm.start_time" required />
                </div>
                <div class="mb-2">
                    <label class="form-label">End Time (Your local time)</label>
                    <input type="datetime-local" class="form-control" v-model="bookingForm.end_time" required />
                </div>
                </div>
                <div class="modal-footer">
                <button class="btn btn-secondary" @click="closeBookingModal" type="button">Cancel</button>
                <button class="btn btn-primary" type="submit">Confirm Booking</button>
                </div>
            </form>
            </div>
        </div>
        </div>

        <Footer />
    </div>
</template>

<script>
import Navbar from '@/components/Navbar.vue'
import Footer from '@/components/Footer.vue'
import { getUserLots, getVehicles, createReservation } from '@/services/api'
import { toast } from 'vue3-toastify'

export default {
    components: { Navbar, Footer },
    data() {
        return {
        lots: [],
        vehicles: [],
        loading: false,
        spotTypes: ['compact', 'standard', 'large', 'motorcycle', 'ev', 'accessible'],
        filters: {
            city: '',
            location: '',
            spotType: ''
        },
        filteredLots: [],
        selectedLot: {},
        bookingForm: {
            lot_id: null,
            vehicle_id: '',
            spot_type: '',
            start_time: '',
            end_time: ''
        }
        }
    },
    methods: {
        async fetchData() {
            this.loading = true
            try {
                const [lotsRes, vehiclesRes] = await Promise.all([getUserLots(), getVehicles()])
                this.lots = lotsRes.data.lots || []
                this.filteredLots = [...this.lots]
                this.vehicles = vehiclesRes.data.vehicles || []
            } catch { toast.error('Failed to load lots') }
            finally { this.loading = false }
        },
        async applyFilters() {
            const params = {}
            if (this.filters.spotType) params.spot_type = this.filters.spotType
            try {
                const { data } = await getUserLots(params)
                let lots = data.lots || []
                if (this.filters.city)
                    lots = lots.filter(l => l.city.toLowerCase().includes(this.filters.city.toLowerCase()))
                if (this.filters.location)
                    lots = lots.filter(l => l.location.toLowerCase().includes(this.filters.location.toLowerCase()))
                this.filteredLots = lots
            } catch { toast.error('Filter failed') }
        },
        clearFilters() {
            this.filters = { city: '', location: '', spotType: '' }
            this.filteredLots = [...this.lots]
        },
        openBookingModal(lot) {
            this.selectedLot = lot
            this.bookingForm = { lot_id: lot.id, vehicle_id: '', spot_type: '', start_time: '', end_time: '' }
            new window.bootstrap.Modal(this.$refs.bookingModal).show()
        },
        closeBookingModal() {
            window.bootstrap.Modal.getInstance(this.$refs.bookingModal)?.hide()
        },
        async submitBooking() {
            const toUTC = s => new Date(new Date(s).getTime() - new Date(s).getTimezoneOffset() * 60000).toISOString()
            try {
                await createReservation({
                    lot_id: this.bookingForm.lot_id,
                    vehicle_id: this.bookingForm.vehicle_id,
                    spot_type: this.bookingForm.spot_type,
                    start_time: toUTC(this.bookingForm.start_time),
                    end_time: toUTC(this.bookingForm.end_time)
                })
                toast.success('Reservation created! 🎉')
                this.closeBookingModal()
                this.fetchData()
            } catch (err) {
                toast.error(err.response?.data?.message || 'Booking failed. Try again.')
            }
        }
    },
    mounted() {
        this.fetchData()
    }
}
</script>

<style scoped>
.card {
    border-radius: 8px;
}
.modal-body label {
    font-weight: 600;
}
</style>
