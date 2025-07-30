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
import { userApi } from '@/services/api'

export default {
    components: { Navbar, Footer },
    data() {
        return {
        lots: [],
        vehicles: [],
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
        const [lotsRes, vehiclesRes] = await Promise.all([
            userApi.get('/lots'),
            userApi.get('/vehicles')
        ])
        this.lots = lotsRes.data.lots
        this.filteredLots = [...this.lots]
        this.vehicles = vehiclesRes.data.vehicles
        },
        applyFilters() {
        this.filteredLots = this.lots.filter(lot => {
            const cityMatch = this.filters.city ? lot.city.toLowerCase().includes(this.filters.city.toLowerCase()) : true
            const locationMatch = this.filters.location ? lot.location.toLowerCase().includes(this.filters.location.toLowerCase()) : true
            const spotTypeMatch = this.filters.spotType ? true : true // backend provides count only
            return cityMatch && locationMatch && spotTypeMatch
        })
        },
        clearFilters() {
        this.filters.city = ''
        this.filters.location = ''
        this.filters.spotType = ''
        this.filteredLots = [...this.lots] // reset to all lots
        },
        openBookingModal(lot) {
        this.selectedLot = lot
        this.bookingForm = {
            lot_id: lot.id,
            vehicle_id: '',
            spot_type: '',
            start_time: '',
            end_time: ''
        }
        const modal = new window.bootstrap.Modal(this.$refs.bookingModal)
        modal.show()
        },
        closeBookingModal() {
        const modal = window.bootstrap.Modal.getInstance(this.$refs.bookingModal)
        modal.hide()
        },
        async submitBooking() {
        try {
        const localToUTC = (datetimeLocalStr) => {
            const local = new Date(datetimeLocalStr)
            return new Date(local.getTime() - local.getTimezoneOffset() * 60000).toISOString()
        }

        const payload = {
            lot_id: this.bookingForm.lot_id,
            vehicle_id: this.bookingForm.vehicle_id,
            spot_type: this.bookingForm.spot_type,
            start_time: localToUTC(this.bookingForm.start_time),
            end_time: localToUTC(this.bookingForm.end_time)
        }
        await userApi.post('/reservations', payload)
        alert("Reservation created successfully.")
        this.closeBookingModal()
        } catch (err) {
            console.error(err)
            alert("Booking failed. Try again.")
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
