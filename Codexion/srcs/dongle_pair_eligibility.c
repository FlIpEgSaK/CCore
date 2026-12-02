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

int	pair_is_eligible_head(t_sim *sim, int dongle_id, int coder_id,
		long now)
{
	t_dongle	*dongle;
	t_req		*head;

	dongle = &sim->dongles[dongle_id];
	head = heap_peek(&dongle->wait_queue);
	if (!head || head->coder_id != coder_id
		|| !request_available(sim, head, now))
		return (0);
	return (1);
}
