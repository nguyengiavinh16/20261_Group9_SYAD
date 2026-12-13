<script lang="ts">
	import { onMount } from 'svelte';
	import { page } from '$app/stores';
	import { goto } from '$app/navigation';
	import { ApiError, apiFetch } from '$lib/api';

	let token = '';
	let step: 'request' | 'set_password' | 'invalid_link' = 'request';
	let email = '';
	let newPassword = '';
	let confirmPassword = '';
	let infoMsg = '';
	let errorMsg = '';
	let submitting = false;

	onMount(async () => {
		const urlToken = $page.url.searchParams.get('token');
		if (urlToken) {
			token = urlToken;
			try {
				const res = await apiFetch<{ valid: boolean }>(
					`/api/auth/password-reset/validate?token=${encodeURIComponent(urlToken)}`
				);
				step = res.valid ? 'set_password' : 'invalid_link';
			} catch {
				step = 'invalid_link';
			}
		}
	});

	async function handleRequestReset() {
		errorMsg = '';
		infoMsg = '';
		submitting = true;
		try {
			const res = await apiFetch('/api/auth/password-reset/request', {
				method: 'POST',
				body: JSON.stringify({ email: email.trim() })
			});
			infoMsg = res.message;
		} catch (e: any) {
			errorMsg = e instanceof ApiError ? e.message : 'Unable to process request.';
		} finally {
			submitting = false;
		}
	}

	async function handleSetPassword() {
		errorMsg = '';
		if (newPassword !== confirmPassword) {
			errorMsg = 'Passwords do not match.';
			return;
		}
		submitting = true;
		try {
			await apiFetch('/api/auth/password-reset/confirm', {
				method: 'POST',
				body: JSON.stringify({
					token,
					new_password: newPassword,
					confirm_password: confirmPassword
				})
			});
			await goto('/login');
		} catch (e: any) {
			errorMsg = e instanceof ApiError ? e.message : 'Failed to reset password.';
		} finally {
			submitting = false;
		}
	}
</script>

<div class="mx-auto max-w-md">
	<div class="card space-y-5 p-6 sm:p-8">
		<h1 class="text-2xl font-bold text-stone-900">Reset Password</h1>

		{#if step === 'invalid_link'}
			<div class="rounded-lg bg-red-50 p-4 text-sm text-red-700">
				This password reset link is invalid, expired, or has already been used.
			</div>
			<button type="button" on:click={() => (step = 'request')} class="btn-primary w-full">
				Request a New Reset Link
			</button>
		{:else if step === 'set_password'}
			<form on:submit|preventDefault={handleSetPassword} class="space-y-4">
				<div>
					<label class="block text-sm font-medium text-stone-700" for="np">New Password *</label>
					<input id="np" type="password" bind:value={newPassword} required minlength="6" class="input-field mt-1" />
				</div>
				<div>
					<label class="block text-sm font-medium text-stone-700" for="cnp">Confirm Password *</label>
					<input id="cnp" type="password" bind:value={confirmPassword} required minlength="6" class="input-field mt-1" />
				</div>
				{#if errorMsg}
					<div class="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">{errorMsg}</div>
				{/if}
				<button type="submit" disabled={submitting} class="btn-primary w-full py-2.5">
					{submitting ? 'Updating...' : 'Update Password'}
				</button>
			</form>
		{:else}
			<form on:submit|preventDefault={handleRequestReset} class="space-y-4">
				<p class="text-sm text-stone-600">Enter your registered email address to receive a password reset link.</p>
				<div>
					<label class="block text-sm font-medium text-stone-700" for="rem">Email *</label>
					<input id="rem" type="email" bind:value={email} required class="input-field mt-1" />
				</div>
				{#if infoMsg}
					<div class="rounded-lg bg-emerald-50 px-3 py-2.5 text-sm text-emerald-700">{infoMsg}</div>
				{/if}
				{#if errorMsg}
					<div class="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">{errorMsg}</div>
				{/if}
				<button type="submit" disabled={submitting} class="btn-primary w-full py-2.5">
					{submitting ? 'Sending...' : 'Send Reset Link'}
				</button>
			</form>
		{/if}
	</div>
</div>
