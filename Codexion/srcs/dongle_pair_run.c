/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   dongle_pair_run.c                                  :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: fida-sil                               +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/16 14:51:00 by fida-sil          #+#    #+#             */
/*   Updated: 2026/11/16 14:51:00 by fida-sil         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"

int	claim_pair(t_pair_state *pair)
{
	heap_remove(&pair->sim->dongles[pair->first_id].wait_queue,
		pair->coder->id, pair->sim->scheduler);
	heap_remove(&pair->sim->dongles[pair->second_id].wait_queue,
		pair->coder->id, pair->sim->scheduler);
	pair->sim->dongles[pair->first_id].is_taken = true;
	pair->sim->dongles[pair->second_id].is_taken = true;
	unlock_all_dongles(pair->sim);
	if (log_dongle_pair(pair->sim, pair->coder->id + 1))
		return (1);
	release_dongle(pair->sim, pair->second_id);
	release_dongle(pair->sim, pair->first_id);
	return (-2);
}

static int	pair_loop(t_pair_state *pair)
{
	int	result;

	result = 2;
	while (result == 2)
		result = attempt_pair(pair);
	if (result != 1)
		remove_pair_request(pair);
	if (result < 0)
		return (report_error("Error: pair acquisition failed\n"), 0);
	return (result);
}

int	acquire_dongle_pair(t_sim *sim, t_coder *coder, int first_id,
		int second_id)
{
	t_pair_state	pair;
	int				tmp;

	pair.sim = sim;
	pair.coder = coder;
	if (first_id > second_id)
	{
		tmp = first_id;
		first_id = second_id;
		second_id = tmp;
	}
	pair.first_id = first_id;
	pair.second_id = second_id;
	pair.request.coder_id = coder->id;
	pthread_mutex_lock(&coder->state_mutex);
	pair.request.priority = coder->last_compile_start + sim->time_to_burnout;
	pthread_mutex_unlock(&coder->state_mutex);
	if (!queue_pair_request(&pair))
		return (report_error("Error: dongle queue is full\n"), 0);
	return (pair_loop(&pair));
}
