<template>
    <div v-if="chartData">
    <Line :data="chartData" :options="options" :height="height" />
    </div>
</template>

<script>
import {
    Chart as ChartJS,
    Title,
    Tooltip,
    Legend,
    LineElement,
    CategoryScale,
    LinearScale,
    PointElement,
} from 'chart.js'
import { Line } from 'vue-chartjs'

ChartJS.register(Title, Tooltip, Legend, LineElement, CategoryScale, LinearScale, PointElement)

export default {
    name: 'LineChart',
    components: { Line },
    props: {
        chartData: Object,
        options: Object,
        height: Number,
    },
}
</script>
