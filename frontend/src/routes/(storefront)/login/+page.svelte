<script lang="ts">
	import { page } from '$app/stores';
	import { goto } from '$app/navigation';
	import { ApiError, apiFetch } from '$lib/api';
	import { refreshCartCount, refreshSession } from '$lib/stores/session';

	let email = '';
	let password = '';
	let errorMsg = '';
	let submitting = false;

	$: registered = $page.url.searchParams.get('registered') === '1';

	async function handleLogin() {
		errorMsg = '';
		submitting = true;
		try {
			await apiFetch('/api/auth/login', {
				method: 'POST',
				body: JSON.stringify({
					email: email.trim(),
					password,
					portal_type: 'storefront'
				})
			});
			await Promise.all([refreshSession(), refreshCartCount()]);
			await goto('/');
		} catch (e: any) {
			errorMsg = e instanceof ApiError ? e.message : 'Invalid email or password.';
		} finally {
			submitting = false;
		}
	}
</script>

<div class="mx-auto max-w-md">
	<div class="card space-y-5 p-6 sm:p-8">
		<h1 class="text-2xl font-bold text-stone-900">Customer Log In</h1>

		{#if registered}
			<div class="rounded-lg bg-emerald-50 px-4 py-2.5 text-sm text-emerald-700">
				Account created! You can now log in.
			</div>
		{/if}

		<form on:submit|preventDefault={handleLogin} class="space-y-4">
			<div>
				<label class="block text-sm font-medium text-stone-700" for="lem">Email</label>
				<input id="lem" type="email" bind:value={email} required class="input-field mt-1" />
			</div>
			<div>
				<label class="block text-sm font-medium text-stone-700" for="lpw">Password</label>
				<input id="lpw" type="password" bind:value={password} required class="input-field mt-1" />
			</div>

			{#if errorMsg}
				<div class="rounded-lg bg-red-50 px-3 py-2.5 text-sm text-red-700">{errorMsg}</div>
			{/if}

			<button type="submit" disabled={submitting} class="btn-primary w-full py-2.5">
				{submitting ? 'Logging in...' : 'Log In'}
			</button>
		</form>

		<div class="flex items-center justify-between text-sm text-stone-600">
			<a href="/reset-password" class="text-brand-600 hover:underline">Forgot Password?</a>
			<a href="/register" class="font-semibold text-brand-600 hover:underline">Register</a>
		</div>
	</div>
</div>
