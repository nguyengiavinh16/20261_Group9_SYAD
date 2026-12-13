<script lang="ts">
	import { onMount } from 'svelte';
	import { page } from '$app/stores';
	import { goto } from '$app/navigation';
	import { ApiError, apiFetch } from '$lib/api';

	let formData: any = null;
	let rating = 5;
	let comment = '';
	let loading = true;
	let submitting = false;
	let errorMsg = '';
	let submittedStatus = '';

	onMount(async () => {
		try {
			const id = $page.params.orderItemId;
			formData = await apiFetch(`/api/reviews/form/${id}`);
			if (formData.existing_review) {
				rating = formData.existing_review.rating;
				comment = formData.existing_review.comment || '';
			}
		} catch (e: any) {
			if (e instanceof ApiError && e.status === 401) {
				await goto('/login');
				return;
			}
			errorMsg = e instanceof ApiError ? e.message : 'Unable to load review form.';
		} finally {
			loading = false;
		}
	});

	async function handleSubmit() {
		errorMsg = '';
		submitting = true;
		try {
			const res = await apiFetch(`/api/reviews/${$page.params.orderItemId}`, {
				method: 'POST',
				body: JSON.stringify({ rating, comment: comment.trim() })
			});
			submittedStatus = res.review.status;
		} catch (e: any) {
			errorMsg = e instanceof ApiError ? e.message : 'Unable to save review.';
		} finally {
			submitting = false;
		}
	}
</script>

<div class="mx-auto max-w-xl">
	{#if loading}
		<div class="py-12 text-center text-sm text-stone-500">Loading...</div>
	{:else if !formData}
		<div class="card p-6 text-red-600">{errorMsg}</div>
	{:else if submittedStatus}
		<div class="card space-y-4 p-8 text-center">
			<h1 class="text-xl font-bold text-stone-900">Review Submitted!</h1>
			<p class="text-sm text-stone-600">
				{#if submittedStatus === 'Pending'}
					Your review was saved as <strong>Pending</strong> and will appear after owner approval.
				{:else}
					Your review has been <strong>Published</strong> on the product page.
				{/if}
			</p>
			<a href="/my-orders" class="btn-primary">Back to My Orders</a>
		</div>
	{:else}
		<div class="card space-y-5 p-6">
			<h1 class="text-xl font-bold text-stone-900">
				{formData.existing_review ? 'Edit Product Review' : 'Write Product Review'}
			</h1>
			<div class="flex items-center gap-4 rounded-lg bg-stone-50 p-3">
				{#if formData.product?.images?.length}
					<img src={formData.product.images[0]} alt={formData.order_item.product_name} class="h-14 w-14 rounded-lg object-cover" />
				{/if}
				<div class="text-sm">
					<p class="font-semibold text-stone-900">{formData.order_item.product_name}</p>
					<p class="text-xs text-stone-500">Order: {formData.order_code}</p>
				</div>
			</div>

			<form on:submit|preventDefault={handleSubmit} class="space-y-4">
				<div>
					<span class="block text-sm font-medium text-stone-700">Rating *</span>
					<div class="mt-2 flex gap-2">
						{#each [1, 2, 3, 4, 5] as star}
							<button
								type="button"
								on:click={() => (rating = star)}
								class="text-2xl {star <= rating ? 'text-amber-400' : 'text-stone-300'}"
							>★</button>
						{/each}
					</div>
				</div>

				<div>
					<label class="block text-sm font-medium text-stone-700" for="rc">Comment (optional)</label>
					<textarea id="rc" rows="4" bind:value={comment} class="input-field mt-1" placeholder="Share your experience with this handmade item..."></textarea>
				</div>

				{#if errorMsg}
					<div class="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">{errorMsg}</div>
				{/if}

				<div class="flex gap-3">
					<button type="submit" disabled={submitting} class="btn-primary flex-1">
						{submitting ? 'Saving...' : 'Submit Review'}
					</button>
					<a href="/my-orders" class="btn-secondary">Cancel</a>
				</div>
			</form>
		</div>
	{/if}
</div>
