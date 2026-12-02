/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   dongle_pair_wait.c                                 :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: fida-sil                               +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/16 14:51:00 by fida-sil          #+#    #+#             */
/*   Updated: 2026/11/16 14:51:00 by fida-sil         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"

long	pair_cooldown_deadline(t_pair_state *pair, long now)
{
	t_dongle	*first;
	t_dongle	*second;
	long		deadline;

	first = &pair->sim->dongles[pair->first_id];
	second = &pair->sim->dongles[pair->second_id];
	deadline = -1;
	if (!first->is_taken && now < first->available_at_ms)
		deadline = first->available_at_ms;
	if (!second->is_taken && now < second->available_at_ms
		&& (deadline < 0 || second->available_at_ms < deadline))
		deadline = second->available_at_ms;
	return (deadline);
}
