<template>
  <div class="challenge-card" :class="{ daily }">
    <div class="card-header">
      <span v-if="daily" class="daily-badge">Wyzwanie dnia</span>
      <h3 class="title">{{ title }}</h3>
      <span class="description">{{ description }}</span>
    </div>
    <ul class="card-details">
      <li><strong>Grasz:</strong> {{ playerColor === 'white' ? 'białymi' : 'czarnymi' }}</li>
      <li><strong>Przeciwnik:</strong> komputer (średni)</li>
      <li><strong>Plansza:</strong> {{ width }}x{{ height }}</li>
    </ul>
    <button class="play-btn" @click="onPlay">Zagraj wyzwanie</button>
  </div>
</template>

<script>
import { playChallenge } from '@/gameActions';

export default {
  name: 'RoomMiniSolo',
  props: {
    id: {
      type: Number,
      required: true
    },
    title: {
      type: String,
      required: true
    },
    description: {
      type: String,
      required: true
    },
    width: {
      type: Number,
      required: true
    },
    height: {
      type: Number,
      required: true
    },
    playerColor: {
      type: String,
      default: 'black'
    },
    daily: {
      type: Boolean,
      default: false
    }
  },
  methods: {
    onPlay() {
      playChallenge({ id: this.id, width: this.width, height: this.height, player_color: this.playerColor });
    }
  }
}
</script>

<style scoped>
.challenge-card {
  background-color: #fff;
  border: 1px solid #ddd;
  border-radius: 6px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.1);
  padding: 16px;
  width: 400px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  margin: 8px;
  transition: transform 0.2s ease;
  transform-style: preserve-3d;
  perspective: 1000px;

}

.card-header {
  margin-bottom: 12px;
}

.challenge-card.daily {
  border: 2px solid #4caf50;
  background: #f1f8f1;
}

.daily-badge {
  display: inline-block;
  margin-bottom: 4px;
  padding: 2px 10px;
  background: #4caf50;
  color: #fff;
  border-radius: 10px;
  font-size: 0.8rem;
  font-weight: bold;
}

.points {
  font-size: 0.9rem;
  color: #555;
}

.title {
  margin: 4px 0 0;
  font-size: 1.1rem;
  color: #333;
}

.card-details {
  list-style: none;
  padding: 0;
  margin: 0 0 12px;
  font-size: 0.9rem;
  color: #444;
}

.card-details li {
  margin-bottom: 4px;
}

.play-btn {
  align-self: flex-middle;
  padding: 8px 12px;
  background-color: #2e7d32;
  color: #fff;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-weight: bold;
}

.play-btn:hover {
  background-color: #27672a;
}
</style>