/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   dongle_pair_eligibility.c                          :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: fida-sil                               +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/16 14:51:00 by fida-sil          #+#    #+#             */
/*   Updated: 2026/11/16 14:51:00 by fida-sil         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"

static int	request_available(t_sim *sim, t_req *request, long now)
{
	t_coder		*coder;
	t_dongle	*left;
	t_dongle	*right;

	coder = &sim->coders[request->coder_id];
	left = &sim->dongles[coder->left_id];
	right = &sim->dongles[coder->right_id];
	return (!left->is_taken && !right->is_taken
		&& now >= left->available_at_ms && now >= right->available_at_ms);
}

static t_req	*find_request(t_heap *queue, int coder_id)
{
	int	index;

	index = 0;
	while (index < queue->size)
	{
		if (queue->items[index].coder_id == coder_id)
			return (&queue->items[index]);
		index++;
	}
	return (NULL);
}

static int	is_blocked_by_other(t_sim *sim, t_heap *queue, t_req *mine,
		long now)
{
	int	index;

	index = 0;
	while (index < queue->size)
	{
		if (queue->items[index].coder_id != mine->coder_id
			&& is_higher_priority(queue->items[index], *mine, sim->scheduler)
			&& request_available(sim, &queue->items[index], now))
			return (1);
		index++;
	}
	return (0);
}

int	pair_is_eligible_head(t_sim *sim, int dongle_id, int coder_id,
		long now)
{
	t_heap	*queue;
	t_req	*mine;

	queue = &sim->dongles[dongle_id].wait_queue;
	mine = find_request(queue, coder_id);
	if (!mine || !request_available(sim, mine, now))
		return (0);
	return (!is_blocked_by_other(sim, queue, mine, now));
}
