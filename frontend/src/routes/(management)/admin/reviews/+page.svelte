<script lang="ts">
	import { onMount } from 'svelte';
	import { ApiError, apiFetch, formatDateTime } from '$lib/api';

	let reviews: any[] = [];
	let statusFilter = '';
	let selectedReview: any = null;
	let replyText = '';
	let loading = true;
	let errorMsg = '';

	async function loadReviews() {
		loading = true;
		try {
			const q = statusFilter ? `?status=${encodeURIComponent(statusFilter)}` : '';
			const res = await apiFetch(`/api/admin/reviews${q}`);
			reviews = res.reviews;
		} finally {
			loading = false;
		}
	}

	onMount(loadReviews);

	async function selectReview(reviewId: number) {
		errorMsg = '';
		const res = await apiFetch(`/api/admin/reviews/${reviewId}`);
		selectedReview = res.review;
		replyText = res.review.reply || '';
	}

	async function moderate(action: 'approve' | 'hide') {
		if (!selectedReview) return;
		const res = await apiFetch(`/api/admin/reviews/${selectedReview.review_id}/moderate`, {
			method: 'POST',
			body: JSON.stringify({ action })
		});
		selectedReview = res.review;
		await loadReviews();
	}

	async function postReply() {
		if (!selectedReview || !replyText.trim()) return;
		errorMsg = '';
		try {
			const res = await apiFetch(`/api/admin/reviews/${selectedReview.review_id}/reply`, {
				method: 'POST',
				body: JSON.stringify({ reply_text: replyText.trim() })
			});
			selectedReview = res.review;
			await loadReviews();
		} catch (e: any) {
			errorMsg = e instanceof ApiError ? e.message : 'Unable to post reply.';
		}
	}
</script>

<div class="space-y-6">
	<div class="flex flex-wrap items-center justify-between gap-4">
		<h1 class="text-2xl font-bold text-stone-900">Review Management</h1>
		<select bind:value={statusFilter} on:change={loadReviews} class="input-field w-44">
			<option value="">All Statuses</option>
			<option value="Pending">Pending</option>
			<option value="Published">Published</option>
			<option value="Hidden">Hidden</option>
		</select>
	</div>

	<div class="card overflow-x-auto">
		{#if loading}
			<div class="p-8 text-center text-sm text-stone-500">Loading reviews...</div>
		{:else if reviews.length === 0}
			<div class="p-8 text-center text-sm text-stone-500">No reviews found.</div>
		{:else}
			<table class="w-full text-left text-sm">
				<thead class="border-b border-stone-200 bg-stone-50 text-xs uppercase text-stone-500">
					<tr>
						<th class="px-4 py-3">Product</th>
						<th class="px-4 py-3">Rating</th>
						<th class="px-4 py-3">Comment</th>
						<th class="px-4 py-3">Status</th>
						<th class="px-4 py-3 text-right">Action</th>
					</tr>
				</thead>
				<tbody class="divide-y divide-stone-200">
					{#each reviews as r}
						<tr>
							<td class="px-4 py-3 font-medium text-stone-900">{r.product_name}</td>
							<td class="px-4 py-3 text-amber-500">{'★'.repeat(r.rating)}</td>
							<td class="px-4 py-3 max-w-xs truncate text-stone-600">{r.comment || '—'}</td>
							<td class="px-4 py-3"><span class="rounded-full bg-stone-100 px-2.5 py-0.5 text-xs font-medium">{r.status}</span></td>
							<td class="px-4 py-3 text-right">
								<button type="button" on:click={() => selectReview(r.review_id)} class="font-medium text-brand-600 hover:underline">
									Open
								</button>
							</td>
						</tr>
					{/each}
				</tbody>
			</table>
		{/if}
	</div>

	{#if selectedReview}
		<div class="card space-y-4 p-6">
			<div class="flex flex-wrap items-center justify-between gap-2">
				<div>
					<h2 class="text-lg font-bold text-stone-900">{selectedReview.product_name}</h2>
					<p class="text-xs text-stone-500">
						By {selectedReview.customer_name} • {formatDateTime(selectedReview.created_at)} • Status: <strong>{selectedReview.status}</strong>
					</p>
				</div>
				<div class="flex gap-2">
					<button type="button" on:click={() => moderate('approve')} class="btn-primary">Approve (Publish)</button>
					<button type="button" on:click={() => moderate('hide')} class="btn-secondary">Hide</button>
				</div>
			</div>

			<div class="rounded-lg bg-stone-50 p-4 text-sm">
				<div class="text-amber-500">{'★'.repeat(selectedReview.rating)}{'☆'.repeat(5 - selectedReview.rating)}</div>
				<p class="mt-2 text-stone-700">{selectedReview.comment || 'No comment text.'}</p>
			</div>

			<form on:submit|preventDefault={postReply} class="space-y-3">
				<label class="block text-sm font-medium text-stone-700" for="rt">Shop Owner Reply</label>
				<textarea id="rt" rows="3" bind:value={replyText} required class="input-field"></textarea>
				{#if errorMsg}<div class="text-sm text-red-600">{errorMsg}</div>{/if}
				<button type="submit" class="btn-primary">Post Reply</button>
			</form>
		</div>
	{/if}
</div>
