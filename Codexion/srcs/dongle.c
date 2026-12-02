/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   dongle.c                                           :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: fida-sil                               +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/16 14:51:00 by fida-sil          #+#    #+#             */
/*   Updated: 2026/11/16 14:51:00 by fida-sil         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"

static int	request_dongle(t_sim *sim, t_coder *coder, t_dongle *dongle)
{
	t_req	request;

	request.coder_id = coder->id;
	pthread_mutex_lock(&coder->state_mutex);
	request.priority = coder->last_compile_start + sim->time_to_burnout;
	pthread_mutex_unlock(&coder->state_mutex);
	request.seq = dongle->req_seq++;
	return (heap_push(&dongle->wait_queue, request, sim->scheduler));
}

int	try_take_dongle(t_sim *sim, t_coder *coder, int dongle_id,
		t_dongle *dongle)
{
	t_req	*head;
	long	now;

	head = heap_peek(&dongle->wait_queue);
	now = now_ms();
	if (now < 0)
		return (report_error("Error: clock_gettime failed\n"), -1);
	if (!head || head->coder_id != coder->id || dongle->is_taken
		|| now < dongle->available_at_ms)
		return (0);
	heap_pop(&dongle->wait_queue, sim->scheduler);
	dongle->is_taken = true;
	pthread_mutex_unlock(&dongle->mutex);
	wake_dongles(sim);
	if (log_state(sim, coder->id + 1, "has taken a dongle"))
		return (1);
	release_dongle(sim, dongle_id);
	return (2);
}

int	acquire_dongle(t_sim *sim, t_coder *coder, int dongle_id)
{
	t_dongle	*dongle;

	dongle = &sim->dongles[dongle_id];
	pthread_mutex_lock(&dongle->mutex);
	if (!request_dongle(sim, coder, dongle))
		return (pthread_mutex_unlock(&dongle->mutex),
			report_error("Error: dongle queue is full\n"), 0);
	pthread_mutex_unlock(&dongle->mutex);
	wake_dongles(sim);
	pthread_mutex_lock(&dongle->mutex);
	return (wait_for_turn(sim, coder, dongle_id, dongle));
}

void	release_dongle(t_sim *sim, int dongle_id)
{
	t_dongle	*dongle;
	long		now;

	dongle = &sim->dongles[dongle_id];
	pthread_mutex_lock(&dongle->mutex);
	now = now_ms();
	dongle->is_taken = false;
	if (now >= 0)
		dongle->available_at_ms = now + sim->dongle_cooldown;
	else
	{
		report_error("Error: clock_gettime failed\n");
		pthread_mutex_lock(&sim->stop_mutex);
		sim->stop = true;
		pthread_mutex_unlock(&sim->stop_mutex);
		dongle->available_at_ms = sim->start_ms;
	}
	pthread_mutex_unlock(&dongle->mutex);
	wake_dongles(sim);
}
