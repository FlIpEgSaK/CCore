/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   routine_phase.c                                    :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: fida-sil                               +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/16 14:51:00 by fida-sil          #+#    #+#             */
/*   Updated: 2026/11/16 14:51:00 by fida-sil         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"

int	start_compile(t_sim *sim, t_coder *coder)
{
	long	now;

	now = now_ms();
	if (now < 0)
		return (report_error("Error: clock_gettime failed\n"), 0);
	pthread_mutex_lock(&coder->state_mutex);
	coder->last_compile_start = now;
	pthread_mutex_unlock(&coder->state_mutex);
	return (log_state(sim, coder->id + 1, "is compiling"));
}

int	record_compile(t_sim *sim, t_coder *coder)
{
	int	done;

	pthread_mutex_lock(&coder->state_mutex);
	coder->compile_count++;
	done = coder->compile_count >= sim->required_compiles;
	coder->finished = done;
	pthread_mutex_unlock(&coder->state_mutex);
	return (done);
}

int	coder_after_compile(t_sim *sim, t_coder *coder, int done)
{
	if (done)
		return (0);
	if (!log_state(sim, coder->id + 1, "is debugging"))
		return (0);
	if (!smart_sleep(sim, sim->time_to_debug))
		return (0);
	if (!log_state(sim, coder->id + 1, "is refactoring"))
		return (0);
	return (smart_sleep(sim, sim->time_to_refactor));
}
