/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   dongle_pair_queue.c                                :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: fida-sil                               +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/16 14:51:00 by fida-sil          #+#    #+#             */
/*   Updated: 2026/11/16 14:51:00 by fida-sil         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"

static int	push_pair_entries(t_pair_state *pair, t_dongle *first,
		t_dongle *second)
{
	pair->request.seq = pair->sim->request_seq++;
	if (!heap_push(&first->wait_queue, pair->request, pair->sim->scheduler))
		return (0);
	if (heap_push(&second->wait_queue, pair->request, pair->sim->scheduler))
		return (1);
	heap_remove(&first->wait_queue, pair->coder->id, pair->sim->scheduler);
	return (0);
}

int	queue_pair_request(t_pair_state *pair)
{
	t_dongle	*first;
	t_dongle	*second;

	first = &pair->sim->dongles[pair->first_id];
	second = &pair->sim->dongles[pair->second_id];
	lock_all_dongles(pair->sim);
	if (!push_pair_entries(pair, first, second))
	{
		unlock_all_dongles(pair->sim);
		return (0);
	}
	unlock_all_dongles(pair->sim);
	return (1);
}

void	remove_pair_request(t_pair_state *pair)
{
	lock_all_dongles(pair->sim);
	heap_remove(&pair->sim->dongles[pair->first_id].wait_queue,
		pair->coder->id, pair->sim->scheduler);
	heap_remove(&pair->sim->dongles[pair->second_id].wait_queue,
		pair->coder->id, pair->sim->scheduler);
	unlock_all_dongles(pair->sim);
}
