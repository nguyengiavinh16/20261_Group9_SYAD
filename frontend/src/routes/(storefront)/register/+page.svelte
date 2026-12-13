<script lang="ts">
	import { goto } from '$app/navigation';
	import { ApiError, apiFetch } from '$lib/api';

	let fullName = '';
	let email = '';
	let password = '';
	let confirmPassword = '';
	let privacyAccepted = false;
	let errorMsg = '';
	let submitting = false;

	async function handleRegister() {
		errorMsg = '';
		if (password !== confirmPassword) {
			errorMsg = 'Passwords do not match.';
			return;
		}
		if (!privacyAccepted) {
			errorMsg = 'Please confirm you have read the privacy notice.';
			return;
		}
		submitting = true;
		try {
			await apiFetch('/api/auth/register', {
				method: 'POST',
				body: JSON.stringify({ full_name: fullName.trim(), email: email.trim(), password })
			});
			await goto('/login?registered=1');
		} catch (e: any) {
			errorMsg = e instanceof ApiError ? e.message : 'Registration failed.';
		} finally {
			submitting = false;
		}
	}
</script>

<div class="mx-auto max-w-md">
	<div class="card space-y-5 p-6 sm:p-8">
		<h1 class="text-2xl font-bold text-stone-900">Create Account</h1>
		<form on:submit|preventDefault={handleRegister} class="space-y-4">
			<div>
				<label class="block text-sm font-medium text-stone-700" for="fn">Full name *</label>
				<input id="fn" bind:value={fullName} required minlength="2" class="input-field mt-1" />
			</div>
			<div>
				<label class="block text-sm font-medium text-stone-700" for="em">Email *</label>
				<input id="em" type="email" bind:value={email} required class="input-field mt-1" />
			</div>
			<div>
				<label class="block text-sm font-medium text-stone-700" for="pw">Password *</label>
				<input id="pw" type="password" bind:value={password} required minlength="6" class="input-field mt-1" />
			</div>
			<div>
				<label class="block text-sm font-medium text-stone-700" for="cpw">Confirm password *</label>
				<input id="cpw" type="password" bind:value={confirmPassword} required minlength="6" class="input-field mt-1" />
			</div>
			<label class="flex items-start gap-2 text-xs text-stone-600">
				<input type="checkbox" bind:checked={privacyAccepted} class="mt-0.5 rounded border-stone-300" />
				<span>I have read and agree to the shop's privacy notice (Decree 13/2023/ND-CP).</span>
			</label>

			{#if errorMsg}
				<div class="rounded-lg bg-red-50 px-3 py-2.5 text-sm text-red-700">{errorMsg}</div>
			{/if}

			<button type="submit" disabled={submitting} class="btn-primary w-full py-2.5">
				{submitting ? 'Creating Account...' : 'Register'}
			</button>
		</form>

		<p class="text-center text-sm text-stone-600">
			Already have an account? <a href="/login" class="font-semibold text-brand-600 hover:underline">Log In</a>
		</p>
	</div>
</div>
