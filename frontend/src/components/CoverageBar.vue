<script setup>
// One nutrient's coverage: what the hay covers, what the added feeds cover,
// and the gap up to 100 % when the ration falls short.
import { computed } from 'vue'

const props = defineProps({
  required: { type: Number, required: true },
  covered: { type: Number, required: true },
  fromHay: { type: Number, required: true },
  onDark: { type: Boolean, default: false }, // drawn on the sage panel
})

// The track shows 0-150 %, so over-coverage stays visible; the tick marks 100 %
const SCALE = 1.5

function share(amount) {
  if (props.required <= 0) {
    return 0
  }
  return amount / props.required
}

const hayShare = computed(() => Math.min(share(props.fromHay), SCALE))
const totalShare = computed(() => Math.min(share(props.covered), SCALE))
const feedShare = computed(() => Math.max(totalShare.value - hayShare.value, 0))
const gapShare = computed(() => Math.max(1 - totalShare.value, 0))

const percent = (fraction) => `${(fraction / SCALE) * 100}%`

const label = computed(() => {
  const total = Math.round(share(props.covered) * 100)
  const hay = Math.round(share(props.fromHay) * 100)
  return `${total} % of the requirement covered: ${hay} % from hay, ${total - hay} % from added feeds`
})
</script>

<template>
  <div class="bar" :class="{ 'on-dark': onDark }" role="img" :aria-label="label">
    <span class="seg hay" :style="{ width: percent(hayShare) }"></span>
    <span class="seg feeds" :style="{ width: percent(feedShare) }"></span>
    <span class="seg gap" :style="{ width: percent(gapShare) }"></span>
    <span class="tick" :style="{ left: percent(1) }"></span>
  </div>
</template>

<style scoped>
.bar {
  position: relative;
  display: flex;
  height: 0.625rem;
  background: var(--cream-dark);
  border-radius: 1px;
}

.seg {
  display: block;
  height: 100%;
  transition: width 0.6s var(--ease-out);
}

.hay {
  background: var(--sage);
}

.feeds {
  background: var(--soil-light);
}

.gap {
  background: repeating-linear-gradient(
    -45deg,
    var(--straw) 0 2px,
    transparent 2px 5px
  );
}

.tick {
  position: absolute;
  top: -0.25rem;
  bottom: -0.25rem;
  width: 2px;
  margin-left: -1px;
  background: var(--ink);
}

.on-dark {
  background: rgb(253 250 245 / 0.14);
}

.on-dark .hay {
  background: var(--sage-pale);
}

.on-dark .feeds {
  background: var(--straw);
}

.on-dark .gap {
  background: repeating-linear-gradient(
    -45deg,
    rgb(237 217 192 / 0.7) 0 2px,
    transparent 2px 5px
  );
}

.on-dark .tick {
  background: var(--white);
}
</style>
