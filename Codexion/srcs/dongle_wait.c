/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   dongle_wait.c                                      :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: fida-sil                               +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/16 14:51:00 by fida-sil          #+#    #+#             */
/*   Updated: 2026/11/16 14:51:00 by fida-sil         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"
#include <errno.h>

static void	make_deadline(long ms, struct timespec *deadline)
{
	deadline->tv_sec = ms / 1000;
	deadline->tv_nsec = (ms % 1000) * 1000000;
}

static void	remove_waiter(t_sim *sim, t_coder *coder, t_dongle *dongle)
{
	heap_remove(&dongle->wait_queue, coder->id, sim->scheduler);
	pthread_mutex_unlock(&dongle->mutex);
	wake_dongles(sim);
}

int	wait_on_dongle(t_dongle *dongle, long available_at, int timed)
{
	struct timespec	deadline;
	int				result;

	if (timed)
	{
		make_deadline(available_at, &deadline);
		result = pthread_cond_timedwait(&dongle->cond, &dongle->mutex,
				&deadline);
		if (!result || result == ETIMEDOUT)
			return (1);
	}
	else
	{
		result = pthread_cond_wait(&dongle->cond, &dongle->mutex);
		if (!result)
			return (1);
	}
	report_error("Error: condition wait failed\n");
	return (0);
}

int	wait_for_turn(t_sim *sim, t_coder *coder, int dongle_id,
		t_dongle *dongle)
{
	t_req	*head;
	int		result;
	long	now;

	while (!sim_stopped(sim))
	{
		result = try_take_dongle(sim, coder, dongle_id, dongle);
		if (result == 1)
			return (1);
		if (result == 2)
			return (0);
		head = heap_peek(&dongle->wait_queue);
		now = now_ms();
		if (result < 0 || now < 0)
			return (remove_waiter(sim, coder, dongle), 0);
		if (head && head->coder_id == coder->id && !dongle->is_taken
			&& now >= dongle->available_at_ms)
			continue ;
		if (!wait_on_dongle(dongle, dongle->available_at_ms,
				head && head->coder_id == coder->id && !dongle->is_taken
				&& now < dongle->available_at_ms))
			return (remove_waiter(sim, coder, dongle), 0);
	}
	remove_waiter(sim, coder, dongle);
	return (0);
}
