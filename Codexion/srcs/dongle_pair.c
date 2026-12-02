/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   dongle_pair.c                                      :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: fida-sil                               +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/16 14:51:00 by fida-sil          #+#    #+#             */
/*   Updated: 2026/11/16 14:51:00 by fida-sil         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"

static int	assess_pair(t_pair_state *pair, long now)
{
	if (pair_is_eligible_head(pair->sim, pair->first_id,
			pair->coder->id, now)
		&& pair_is_eligible_head(pair->sim, pair->second_id,
			pair->coder->id, now))
		return (claim_pair(pair));
	return (2);
}

static int	wait_pair(t_pair_state *pair, long now)
{
	t_dongle	*anchor;
	long		deadline;
	int			result;

	if (now < 0)
		return (unlock_all_dongles(pair->sim), -1);
	deadline = pair_cooldown_deadline(pair, now);
	anchor = &pair->sim->dongles[pair->first_id];
	unlock_all_dongles(pair->sim);
	pthread_mutex_lock(&anchor->mutex);
	if (deadline < 0 || deadline > now + 1)
		deadline = now + 1;
	result = wait_on_dongle(anchor, deadline, deadline >= 0);
	pthread_mutex_unlock(&anchor->mutex);
	if (!result)
		return (-1);
	return (2);
}

static int	finish_attempt(t_pair_state *pair, int result)
{
	if (result == 1)
		return (1);
	if (result == -2)
		return (0);
	unlock_all_dongles(pair->sim);
	return (result);
}

int	attempt_pair(t_pair_state *pair)
{
	long	now;
	int		result;

	lock_all_dongles(pair->sim);
	if (sim_stopped(pair->sim))
		result = 0;
	else
	{
		now = now_ms();
		result = -1;
		if (now >= 0)
			result = assess_pair(pair, now);
	}
	if (result == 2)
		return (wait_pair(pair, now));
	return (finish_attempt(pair, result));
}
