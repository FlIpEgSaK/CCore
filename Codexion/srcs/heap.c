/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   heap.c                                             :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: fida-sil                               +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/16 14:51:00 by fida-sil          #+#    #+#             */
/*   Updated: 2026/11/16 14:51:00 by fida-sil         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"

bool	is_higher_priority(t_req a, t_req b, t_sched_type policy)
{
	if (policy == SCHED_POLICY_FIFO)
		return (a.seq < b.seq);
	if (a.priority != b.priority)
		return (a.priority < b.priority);
	if (a.seq != b.seq)
		return (a.seq < b.seq);
	return (a.coder_id < b.coder_id);
}

int	heap_push(t_heap *heap, t_req req, t_sched_type policy)
{
	if (heap->size >= heap->capacity)
		return (0);
	heap->items[heap->size] = req;
	heap_repair(heap, heap->size, policy);
	heap->size++;
	return (1);
}

t_req	heap_pop(t_heap *heap, t_sched_type policy)
{
	t_req	top;

	top.coder_id = -1;
	top.priority = 0;
	top.seq = 0;
	if (heap->size == 0)
		return (top);
	top = heap->items[0];
	heap->size--;
	if (heap->size == 0)
		return (top);
	heap->items[0] = heap->items[heap->size];
	heap_repair(heap, 0, policy);
	return (top);
}

t_req	*heap_peek(t_heap *heap)
{
	if (heap->size == 0)
		return (NULL);
	return (&heap->items[0]);
}

int	heap_remove(t_heap *heap, int coder_id, t_sched_type policy)
{
	int	index;

	index = 0;
	while (index < heap->size && heap->items[index].coder_id != coder_id)
		index++;
	if (index == heap->size)
		return (0);
	heap->size--;
	if (index == heap->size)
		return (1);
	heap->items[index] = heap->items[heap->size];
	heap_repair(heap, index, policy);
	return (1);
}
