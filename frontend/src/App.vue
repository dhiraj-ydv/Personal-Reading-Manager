<script setup lang="ts">
import { ref, onMounted, computed } from 'vue';
import type { ReadingItem, ReadingItemCreate } from './types';

const items = ref<ReadingItem[]>([]);
const loading = ref(true);
const error = ref<string | null>(null);
const editingItem = ref<ReadingItem | null>(null);

const newItem = ref<ReadingItemCreate>({
  title: '',
  type: '',
  author: '',
  status: '',
  rating: 5,
  url: '',
  extra_data: {}
});

const API_URL = 'http://localhost:8000';

async function fetchItems() {
  loading.value = true;
  try {
    const response = await fetch(`${API_URL}/items/`);
    if (!response.ok) throw new Error('Failed to fetch items');
    items.value = await response.json();
  } catch (err) {
    error.value = err instanceof Error ? err.message : 'An error occurred';
  } finally {
    loading.value = false;
  }
}

async function addItem() {
  if (!newItem.value.title) return;
  try {
    if (editingItem.value) {
      const response = await fetch(`${API_URL}/items/${editingItem.value.id}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(newItem.value)
      });
      if (!response.ok) throw new Error('Failed to update item');
      const updated = await response.json();
      const index = items.value.findIndex(i => i.id === updated.id);
      if (index !== -1) items.value[index] = updated;
      editingItem.value = null;
    } else {
      const response = await fetch(`${API_URL}/items/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(newItem.value)
      });
      if (!response.ok) throw new Error('Failed to add item');
      const addedItem = await response.json();
      items.value.unshift(addedItem);
    }
    // Reset form
    newItem.value = {
      title: '',
      type: '',
      author: '',
      status: '',
      rating: 5,
      url: '',
      extra_data: {}
    };
  } catch (err) {
    error.value = err instanceof Error ? err.message : 'An error occurred';
  }
}

function startEditing(item: ReadingItem) {
  editingItem.value = item;
  newItem.value = {
    title: item.title,
    type: item.type || '',
    author: item.author || '',
    status: item.status || '',
    rating: item.rating || 5,
    url: item.url || '',
    extra_data: item.extra_data || {}
  };
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

function cancelEdit() {
  editingItem.value = null;
  newItem.value = {
    title: '',
    type: '',
    author: '',
    status: '',
    rating: 5,
    url: '',
    extra_data: {}
  };
}

async function deleteItem(id: number) {
  try {
    const response = await fetch(`${API_URL}/items/${id}`, {
      method: 'DELETE'
    });
    if (!response.ok) throw new Error('Failed to delete item');
    items.value = items.value.filter(item => item.id !== id);
  } catch (err) {
    error.value = err instanceof Error ? err.message : 'An error occurred';
  }
}

async function updateStatus(item: ReadingItem, newStatus: string) {
    try {
        const response = await fetch(`${API_URL}/items/${item.id}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ ...item, status: newStatus })
        });
        if (!response.ok) throw new Error('Failed to update status');
        const updated = await response.json();
        const index = items.value.findIndex(i => i.id === item.id);
        if (index !== -1) items.value[index] = updated;
    } catch (err) {
        error.value = err instanceof Error ? err.message : 'An error occurred';
    }
}

onMounted(fetchItems);

const filterType = ref('all');
const searchQuery = ref('');

const filteredItems = computed(() => {
  return items.value.filter(item => {
    const matchesType = filterType.value === 'all' || item.type === filterType.value;
    const matchesSearch = item.title.toLowerCase().includes(searchQuery.value.toLowerCase()) || 
                          (item.author && item.author.toLowerCase().includes(searchQuery.value.toLowerCase()));
    return matchesType && matchesSearch;
  });
});

function getTypeColor(type: string | undefined) {
  const colors: Record<string, string> = {
    'book': 'bg-blue-100 text-blue-700',
    'paper': 'bg-purple-100 text-purple-700',
    'journal': 'bg-green-100 text-green-700',
    'article': 'bg-orange-100 text-orange-700'
  };
  return type ? (colors[type] || 'bg-gray-100 text-gray-700') : 'bg-gray-100 text-gray-700';
}

function getStatusColor(status: string) {
    const colors: Record<string, string> = {
        'to-read': 'bg-yellow-100 text-yellow-700',
        'reading': 'bg-blue-100 text-blue-700',
        'completed': 'bg-green-100 text-green-700'
    };
    return colors[status] || 'bg-gray-100 text-gray-700';
}
</script>

<template>
  <div class="min-h-screen bg-gray-50 py-8 px-4 sm:px-6 lg:px-8">
    <div class="max-w-4xl mx-auto">
      <header class="mb-8 text-center">
        <h1 class="text-3xl font-bold text-gray-900">Personal Reading Manager</h1>
        <p class="mt-2 text-gray-600">Keep track of your books, papers, and more.</p>
      </header>

      <!-- Add/Edit Item Form -->
      <section class="bg-white rounded-lg shadow p-6 mb-8 border-t-4" :class="editingItem ? 'border-yellow-500' : 'border-blue-500'">
        <h2 class="text-xl font-semibold mb-4 text-gray-800">{{ editingItem ? 'Edit Item' : 'Add New Item' }}</h2>
        <form @submit.prevent="addItem" class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div class="flex flex-col">
            <label class="text-sm font-medium text-gray-700 mb-1">Title <span class="text-red-500">*</span></label>
            <input v-model="newItem.title" type="text" placeholder="Title" required
              class="border rounded-md px-3 py-2 focus:ring-2 focus:ring-blue-500 outline-none" />
          </div>
          <div class="flex flex-col">
            <label class="text-sm font-medium text-gray-700 mb-1">Author</label>
            <input v-model="newItem.author" type="text" placeholder="Author"
              class="border rounded-md px-3 py-2 focus:ring-2 focus:ring-blue-500 outline-none" />
          </div>
          <div class="flex flex-col">
            <label class="text-sm font-medium text-gray-700 mb-1">Type</label>
            <select v-model="newItem.type" class="border rounded-md px-3 py-2 outline-none">
              <option value="">Not Specified</option>
              <option value="book">Book</option>
              <option value="paper">Paper</option>
              <option value="article">Article</option>
              <option value="journal">Journal</option>
              <option value="other">Other</option>
            </select>
          </div>
          <div class="flex flex-col">
            <label class="text-sm font-medium text-gray-700 mb-1">Status</label>
            <select v-model="newItem.status" class="border rounded-md px-3 py-2 outline-none">
              <option value="">Not Specified</option>
              <option value="to-read">To Read</option>
              <option value="reading">Currently Reading</option>
              <option value="completed">Completed</option>
            </select>
          </div>
          <div class="flex flex-col md:col-span-2">
            <label class="text-sm font-medium text-gray-700 mb-1">Source URL</label>
            <input v-model="newItem.url" type="url" placeholder="https://example.com/source"
              class="border rounded-md px-3 py-2 focus:ring-2 focus:ring-blue-500 outline-none" />
          </div>
          <div class="md:col-span-2 flex justify-end gap-2">
            <button v-if="editingItem" type="button" @click="cancelEdit"
              class="bg-gray-200 text-gray-700 px-6 py-2 rounded-md hover:bg-gray-300 transition font-medium">
              Cancel
            </button>
            <button type="submit" 
              class="text-white px-6 py-2 rounded-md transition font-medium"
              :class="editingItem ? 'bg-yellow-600 hover:bg-yellow-700' : 'bg-blue-600 hover:bg-blue-700'">
              {{ editingItem ? 'Update Item' : 'Add Item' }}
            </button>
          </div>
        </form>
      </section>

      <!-- Filters and Search -->
      <div class="flex flex-col md:flex-row gap-4 mb-6">
        <div class="flex-1 relative">
          <input v-model="searchQuery" type="text" placeholder="Search by title or author..."
            class="w-full border rounded-md pl-10 pr-4 py-2 focus:ring-2 focus:ring-blue-500 outline-none" />
          <svg class="w-5 h-5 absolute left-3 top-2.5 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
          </svg>
        </div>
        <select v-model="filterType" class="border rounded-md px-3 py-2 outline-none">
          <option value="all">All Types</option>
          <option value="book">Books</option>
          <option value="paper">Papers</option>
          <option value="article">Articles</option>
          <option value="journal">Journals</option>
        </select>
      </div>

      <!-- Reading List -->
      <div v-if="loading" class="text-center py-12">
        <div class="inline-block animate-spin rounded-full h-8 w-8 border-t-2 border-b-2 border-blue-600"></div>
        <p class="mt-4 text-gray-600">Loading your reading list...</p>
      </div>

      <div v-else-if="error" class="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-md mb-6">
        {{ error }}
      </div>

      <div v-else class="space-y-4">
        <div v-if="filteredItems.length === 0" class="text-center py-12 bg-white rounded-lg border border-dashed border-gray-300">
          <p class="text-gray-500">No items found matching your criteria.</p>
        </div>

        <div v-for="item in filteredItems" :key="item.id" 
          class="bg-white rounded-lg shadow p-5 flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 border-l-4 border-blue-500 transition hover:shadow-md">
          <div class="flex-1">
            <div class="flex items-center gap-2 mb-1">
              <h3 class="text-lg font-bold text-gray-900">{{ item.title }}</h3>
              <span v-if="item.type" :class="['px-2 py-0.5 rounded text-xs font-medium uppercase tracking-wider', getTypeColor(item.type)]">
                {{ item.type }}
              </span>
            </div>
            <p v-if="item.author" class="text-sm text-gray-600">by <span class="font-medium text-gray-800">{{ item.author }}</span></p>
            <div v-if="item.url" class="mt-1">
              <a :href="item.url" target="_blank" class="text-xs text-blue-500 hover:underline flex items-center gap-1">
                <svg class="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14" /></svg>
                View Source
              </a>
            </div>
            <div class="flex items-center gap-3 mt-2">
                <span v-if="item.status" :class="['px-2 py-0.5 rounded-full text-xs font-medium', getStatusColor(item.status)]">
                    {{ item.status.replace('-', ' ') }}
                </span>
                <div class="flex gap-2">
                    <button v-if="item.status !== 'reading'" @click="updateStatus(item, 'reading')" class="text-xs text-blue-600 hover:underline">Mark as Reading</button>
                    <button v-if="item.status !== 'completed'" @click="updateStatus(item, 'completed')" class="text-xs text-green-600 hover:underline">Mark as Completed</button>
                    <button v-if="item.status !== 'to-read'" @click="updateStatus(item, 'to-read')" class="text-xs text-yellow-600 hover:underline">Mark as To Read</button>
                </div>
            </div>
          </div>
          
          <div class="flex gap-3 self-end sm:self-center">
            <button @click="startEditing(item)" class="p-2 text-gray-400 hover:text-yellow-600 transition" title="Edit">
              <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" /></svg>
            </button>
            <a :href="`https://www.google.com/search?q=${encodeURIComponent(item.title + (item.author ? ' ' + item.author : ''))}`" 
               target="_blank" class="p-2 text-gray-400 hover:text-blue-600 transition" title="Search Online">
              <svg class="w-5 h-5" fill="currentColor" viewBox="0 0 24 24"><path d="M15.5 14h-.79l-.28-.27A6.471 6.471 0 0 0 16 9.5 6.5 6.5 0 1 0 9.5 16c1.61 0 3.09-.59 4.23-1.57l.27.28v.79l5 4.99L20.49 19l-4.99-5zm-6 0C7.01 14 5 11.99 5 9.5S7.01 5 9.5 5 14 7.01 14 9.5 11.99 14 9.5 14z"/></svg>
            </a>
            <button @click="deleteItem(item.id)" class="p-2 text-gray-400 hover:text-red-600 transition" title="Delete">
              <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" /></svg>
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style>
/* Any additional custom styles can go here */
</style>
