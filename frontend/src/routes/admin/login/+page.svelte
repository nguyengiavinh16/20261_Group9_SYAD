<script lang="ts">
	import { goto } from '$app/navigation';
	import { ApiError, apiFetch } from '$lib/api';
	import { refreshSession } from '$lib/stores/session';

	let email = '';
	let password = '';
	let errorMsg = '';
	let submitting = false;

	async function handleAdminLogin() {
		errorMsg = '';
		submitting = true;
		try {
			await apiFetch('/api/auth/login', {
				method: 'POST',
				body: JSON.stringify({
					email: email.trim(),
					password,
					portal_type: 'admin'
				})
			});
			await refreshSession();
			await goto('/admin/dashboard');
		} catch (e: any) {
			errorMsg = e instanceof ApiError ? e.message : 'Invalid email or password.';
		} finally {
			submitting = false;
		}
	}
</script>

<div class="flex min-h-screen items-center justify-center bg-stone-100 p-4">
	<div class="card w-full max-w-md space-y-5 p-8">
		<div>
			<span class="text-xs font-semibold uppercase tracking-wider text-brand-600">Management Portal</span>
			<h1 class="mt-1 text-2xl font-bold text-stone-900">Owner & Admin Log In</h1>
			<p class="mt-1 text-xs text-stone-500">Separate secure login route for shop administration (C10).</p>
		</div>

		<form on:submit|preventDefault={handleAdminLogin} class="space-y-4">
			<div>
				<label class="block text-sm font-medium text-stone-700" for="aem">Email</label>
				<input id="aem" type="email" bind:value={email} required class="input-field mt-1" />
			</div>
			<div>
				<label class="block text-sm font-medium text-stone-700" for="apw">Password</label>
				<input id="apw" type="password" bind:value={password} required class="input-field mt-1" />
			</div>

			{#if errorMsg}
				<div class="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">{errorMsg}</div>
			{/if}

			<button type="submit" disabled={submitting} class="btn-primary w-full py-2.5">
				{submitting ? 'Signing in...' : 'Sign In to Management'}
			</button>
		</form>

		<div class="flex justify-between text-xs text-stone-500">
			<a href="/reset-password" class="hover:text-brand-600">Forgot Password?</a>
			<a href="/" class="hover:text-brand-600">← Back to Storefront</a>
		</div>
	</div>
</div>
